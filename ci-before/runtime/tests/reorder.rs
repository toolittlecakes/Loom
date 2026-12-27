#![forbid(unsafe_code)]
use loom_runtime::{
    binary::DecodeProfile,
    document::decode,
    model::{SlotId, Trust, Value},
    session::{Event, Input, Session},
};

const FIXTURES: [&str; 6] = [
    "4c4f4f4d0400050007666f6c64657273036c6f67026964016e00020106000203000004030100090001090f0104010002000403030102000a0100020004030301000200040304090101060001010001020303000100010300100003270100280101720300010000000001010200000700",
    "4c4f4f4d0400050007666f6c64657273036c6f67026964016e00020106000203000004030100090001090f0104010002000403030102000a010002000403030100020004030409010106000101000102040300010001030010000327010028010172030001000d000001010c000001020300000700",
    "4c4f4f4d0400040007666f6c64657273036c6f6702696400020106000203000003030100090001090f0104010002000403030d0100000302040100000304040100000300040100000306040b0401010000020303000100010100100003270100280101720300010000000001010200000700",
    "4c4f4f4d0400040007666f6c64657273036c6f6702696400020106000203000003030100090001090f0104010002000403030d0100000302040100000304040100000300040100000306040b040101000002040300010001010010000327010028010172030001000d000001010c000001020300000700",
    "4c4f4f4d0400040007666f6c64657273036c6f6702696400020106000203000004010100020200030305020000031406020201060005020003030201090101060001010001020303000100010300100003270100280101720300010000000001010200000700",
    "4c4f4f4d0400040007666f6c64657273036c6f670269640002010600020300000401010002020003030502000003140602020106000502000303020109010106000101000102040300010001030010000327010028010172030001000d000001010c000001020300000700",
];

fn fixture(index: usize) -> Vec<u8> {
    let seed = FIXTURES[index];
    (0..seed.len())
        .step_by(2)
        .map(|i| u8::from_str_radix(&seed[i..i + 2], 16).unwrap())
        .collect()
}

fn with_folders<T>(names: &str, changed: Option<&str>, f: impl FnOnce(Input<'_>) -> T) -> T {
    let fields: Vec<_> = names
        .as_bytes()
        .iter()
        .map(|b| {
            let name = std::str::from_utf8(std::slice::from_ref(b)).unwrap();
            [
                ("id", Input::Text(name)),
                ("n", Input::Int(if Some(name) == changed { 5 } else { 0 })),
            ]
        })
        .collect();
    let rows: Vec<_> = fields.iter().map(|row| Input::Record(row)).collect();
    f(Input::List(&rows))
}

fn open<'a>(data: &'a [u8], trust: Trust) -> (Session<'a>, u32) {
    let mut page = with_folders("abcd", None, |folders| {
        if trust == Trust::App {
            Session::open_with_state(
                decode(data, DecodeProfile::Bundled).unwrap(),
                trust,
                &[(SlotId(0), folders)],
            )
            .unwrap()
        } else {
            Session::open_restricted(data, trust, &[(SlotId(0), folders)], &[]).unwrap()
        }
    });
    let instance = page.instances().iter().position(|i| i.kind == 16).unwrap();
    let id = page.instances()[instance].identity;
    if page.lazy_rows(id).is_some() {
        page.step(&[Event::Rows(id, 0..4)]).unwrap();
    }
    (page, instance as u32)
}

fn labels(page: &Session<'_>) -> Vec<String> {
    page.properties()
        .iter()
        .filter(|p| p.key == 0)
        .map(|p| page.values().text(p.value).unwrap())
        .collect()
}

#[test]
fn moving_over_positions_is_not_applied_twice_when_the_handler_updates_the_list() {
    for index in [2, 3] {
        let data = fixture(index);
        let (mut page, instance) = open(&data, Trust::App);
        page.step(&[Event::Move {
            instance,
            from: 0,
            to: 2,
        }])
        .unwrap();
        assert_eq!(labels(&page), ["b", "c", "a", "d"]);
        page.step(&[Event::Refresh]).unwrap();
        assert_eq!(labels(&page), ["b", "c", "a", "d"]);
    }
}

#[test]
fn moved_order_survives_content_changes_and_ends_when_keys_change() {
    for index in [0, 1] {
        let data = fixture(index);
        let (mut page, instance) = open(&data, Trust::App);
        let identities = |s: &Session<'_>| {
            s.instances()
                .iter()
                .filter(|i| i.row_index.is_some())
                .map(|i| i.identity)
                .collect::<Vec<_>>()
        };
        let mut order = identities(&page);
        order[..3].rotate_left(1);
        page.step(&[Event::Move {
            instance,
            from: 0,
            to: 2,
        }])
        .unwrap();
        assert_eq!(labels(&page), ["b0", "c0", "a0", "d0"]);
        assert_eq!(identities(&page), order);
        with_folders("abcd", Some("b"), |v| {
            page.step(&[Event::Set(SlotId(0), v)])
        })
        .unwrap();
        assert_eq!(labels(&page), ["b5", "c0", "a0", "d0"]);
        assert_eq!(identities(&page), order);
        if index == 1 {
            let id = page.instances()[instance as usize].identity;
            page.step(&[Event::Rows(id, 3..4)]).unwrap();
            with_folders("bcad", None, |v| page.step(&[Event::Set(SlotId(0), v)])).unwrap();
            page.step(&[Event::Rows(id, 0..4)]).unwrap();
        } else {
            with_folders("bcad", None, |v| page.step(&[Event::Set(SlotId(0), v)])).unwrap();
        }
        assert_eq!(labels(&page), ["b0", "c0", "a0", "d0"]);
    }
}

#[test]
fn row_indices_follow_moves_and_invalid_moves_roll_back_the_batch() {
    for index in [4, 5] {
        let data = fixture(index);
        for trust in [Trust::App, Trust::Untrusted] {
            let (mut page, instance) = open(&data, trust);
            let move_row = |from, to| Event::Move { instance, from, to };
            let before = page.values().text(page.state()[0]).unwrap();
            page.step(&[move_row(2, 1)]).unwrap();
            assert_eq!(labels(&page), ["a0", "c1", "b2", "d3"]);
            assert_eq!(page.state()[1], Value::Int(21));
            assert_eq!(page.values().text(page.state()[0]).unwrap(), before);
            let revision = page.revision();
            assert!(page.step(&[move_row(0, 3), move_row(0, 4)]).is_err());
            assert_eq!(page.revision(), revision);
            assert_eq!(labels(&page), ["a0", "c1", "b2", "d3"]);
            page.step(&[move_row(1, 2)]).unwrap();
            assert_eq!(labels(&page), ["a0", "b1", "c2", "d3"]);
            assert_eq!(page.state()[1], Value::Int(12));
        }
    }
}
