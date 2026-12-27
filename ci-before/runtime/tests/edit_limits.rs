#![forbid(unsafe_code)]
use loom_runtime::{
    binary::DecodeProfile,
    document::decode,
    model::{SlotId, Trust, Value},
    session::{Event, Input, ListOp, Session},
};

const FIXTURES: [&str; 3] = [
    "4c4f4f4d0400030004726f77730361646400010106000002030100090001090101010200010101000101030001000100000001020100000700",
    "4c4f4f4d04000500016c067363616c6172046e65737403616464000101060000060301000900010a01010003020100030a010003040101000100030e03010b000102010b0003040101000501030001000100000003020000030001040002000700",
    "4c4f4f4d0a000c0004726f7773026964046e616d650474616773036e65770361646403707574037461670672656e616d6503637574046b656570000001010600000801010002020003020402000303000500060d0102000102010e010002000403040b00060d02010b010600120d0e010002000403040100050504010000030002000915030601010003010b0003040105000304050105000303060102000301000007030300010001020010000227010028010101000d0000010102060601000702010802020901030a01040b010500070000",
];

fn fixture(index: usize) -> Vec<u8> {
    let seed = FIXTURES[index];
    (0..seed.len())
        .step_by(2)
        .map(|i| u8::from_str_radix(&seed[i..i + 2], 16).unwrap())
        .collect()
}

fn page<'a>(data: &'a [u8], rows: &[Input<'_>]) -> Session<'a> {
    Session::open_with_state(
        decode(data, DecodeProfile::Bundled).unwrap(),
        Trust::App,
        &[(SlotId(0), Input::List(rows))],
    )
    .unwrap()
}

fn list<'a>(s: &'a Session<'_>, value: Value) -> &'a [Value] {
    let Value::List(range) = value else {
        panic!("{value:?}")
    };
    s.values().list(range).unwrap()
}

fn rows<'a>(s: &'a Session<'_>) -> &'a [Value] {
    list(s, s.state()[0])
}

fn add(s: &mut Session<'_>, v: Input<'_>) {
    s.step(&[Event::Handler("add", &[v])]).unwrap();
}

#[test]
fn append_charges_the_existing_list_and_the_new_item() {
    let data = fixture(0);
    let group = vec![Input::Int(0); 1023];
    let initial = vec![Input::List(&group); 1023];
    let mut s = page(&data, &initial);
    let over = vec![Input::Int(1); 1023];
    add(&mut s, Input::List(&over));
    assert_eq!(rows(&s).len(), 1023);
    add(&mut s, Input::List(&over[..1022]));
    assert_eq!(rows(&s).len(), 1024);
    assert_eq!(list(&s, rows(&s)[1023]), [Value::Int(1); 1022]);
    add(&mut s, Input::List(&[]));
    assert_eq!(rows(&s).len(), 1024);
    add(&mut s, Input::Int(5));
    assert_eq!(rows(&s).last(), Some(&Value::Int(5)));
}

#[test]
fn append_checks_depth_inside_the_list() {
    fn nest(s: &mut Session<'_>, depth: usize, v: Input<'_>) {
        if depth > 0 {
            nest(s, depth - 1, Input::List(&[v]));
        } else {
            add(s, Input::List(&[v]));
            assert!(rows(s).is_empty());
            add(s, v);
        }
    }
    let data = fixture(0);
    let mut s = page(&data, &[]);
    nest(&mut s, 31, Input::Int(1));
    let mut value = s.state()[0];
    for _ in 0..32 {
        let [child] = list(&s, value) else { panic!() };
        value = *child;
    }
    assert_eq!(value, Value::Int(1));
}

#[test]
fn scalar_edits_skip_the_walk_only_for_app_pages() {
    let data = fixture(1);
    let group = vec![Input::Int(0); 1000];
    let initial = vec![Input::List(&group); 1100];
    assert!(
        Session::open_restricted(
            &data,
            Trust::Untrusted,
            &[(SlotId(0), Input::List(&initial))],
            &[]
        )
        .is_err()
    );
    let mut s = page(&data, &initial);
    for name in ["scalar", "add", "nest"] {
        s.step(&[Event::Handler(name, &[])]).unwrap();
    }
    assert_eq!(rows(&s)[1], Value::Int(5));
    assert_eq!(rows(&s).last(), Some(&Value::Int(7)));
    assert_eq!(list(&s, rows(&s)[2]), [Value::Int(0); 1000]);
}

#[derive(Clone)]
struct Expected {
    id: i64,
    groups: usize,
    tags: Vec<usize>,
    renamed: bool,
}

impl Expected {
    fn nodes(&self) -> usize {
        3 + usize::from(self.renamed)
            + self.groups * 1000
            + self.tags.iter().map(|&n| 1 + n * 1000).sum::<usize>()
    }
}

fn field(s: &Session<'_>, row: Value, name: &str) -> Option<Value> {
    let Value::Record(id) = row else { panic!() };
    let (keys, values) = s.values().record(id).unwrap();
    keys.iter()
        .position(|&key| s.values().string(key).unwrap() == name)
        .map(|i| values[i])
}

fn check_groups(s: &Session<'_>, groups: &[Value]) {
    for &group in groups {
        let values = list(s, group);
        assert_eq!(values.len(), 999);
        assert!(values.iter().all(|&v| v == Value::Int(0)));
    }
}

#[test]
fn list_edits_keep_the_value_budget_in_any_order() {
    let data = fixture(2);
    let mut s = page(&data, &[]);
    let group = vec![Input::Int(0); 999];
    let groups = vec![Input::List(&group); 500];
    let sizes = [0, 1, 60, 200, 500];
    let mut expected = Vec::<Expected>::new();
    let mut refused = 0;
    let mut bits = 11u64;
    let mut random = |n: usize| {
        bits = bits
            .wrapping_mul(6_364_136_223_846_793_005)
            .wrapping_add(1_442_695_040_888_963_407);
        ((bits ^ (bits >> 29)) >> 33) as usize % n
    };
    for step in 0..160 {
        let mut i = random(expected.len().max(1));
        let index = Input::Int(i as i64);
        let action = random(if expected.is_empty() { 1 } else { 10 });
        let replacement = match action {
            0..=4 => {
                let n = sizes[random(5)];
                let fields = [
                    ("id", Input::Int(step)),
                    ("tags", Input::List(&groups[..n])),
                ];
                let row = Input::Record(&fields);
                if action == 4 {
                    s.step(&[Event::Handler("put", &[index, row])]).unwrap();
                } else {
                    i = expected.len();
                    add(&mut s, row);
                }
                Some(Expected {
                    id: step,
                    groups: n,
                    tags: vec![],
                    renamed: false,
                })
            }
            5 => {
                let n = sizes[random(3)];
                s.step(&[Event::Handler("tag", &[index, Input::List(&groups[..n])])])
                    .unwrap();
                let mut row = expected[i].clone();
                row.tags.push(n);
                Some(row)
            }
            6 => {
                s.step(&[Event::Handler("rename", &[index])]).unwrap();
                expected[i].renamed = true;
                None
            }
            7 => {
                s.step(&[Event::Handler("cut", &[index])]).unwrap();
                expected.remove(i);
                None
            }
            8 => {
                s.step(&[Event::Handler("keep", &[index])]).unwrap();
                expected.truncate(i);
                None
            }
            _ => {
                let row = expected.remove(i);
                s.apply_list_ops(
                    SlotId(0),
                    None,
                    &[ListOp::Remove {
                        key: Input::Int(row.id),
                        at: None,
                    }],
                )
                .unwrap();
                None
            }
        };
        if let Some(row) = replacement {
            let before = expected.get(i).map_or(0, Expected::nodes);
            let after = row.nodes();
            let total = 1 + expected.iter().map(Expected::nodes).sum::<usize>();
            if after > before && total - before + after > 1 << 20 {
                refused += 1;
            } else if i == expected.len() {
                expected.push(row);
            } else {
                expected[i] = row;
            }
        }
        if random(3) == 0 {
            s.step(&[]).unwrap();
        }
        assert_eq!(rows(&s).len(), expected.len(), "step {step}");
        for (&row, want) in rows(&s).iter().zip(&expected) {
            assert_eq!(
                field(&s, row, "id"),
                Some(Value::Int(want.id)),
                "step {step}"
            );
            assert_eq!(
                field(&s, row, "name").map(|v| s.values().text(v).unwrap()),
                want.renamed.then(|| "new".to_owned()),
                "step {step}"
            );
            let tags = list(&s, field(&s, row, "tags").unwrap());
            assert_eq!(tags.len(), want.groups + want.tags.len(), "step {step}");
            check_groups(&s, &tags[..want.groups]);
            for (&nested, &len) in tags[want.groups..].iter().zip(&want.tags) {
                let items = list(&s, nested);
                assert_eq!(items.len(), len, "step {step}");
                check_groups(&s, items);
            }
        }
    }
    assert!(refused > 5);
}
