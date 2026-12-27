#![forbid(unsafe_code)]
use loom_runtime::binary::DecodeProfile;
use loom_runtime::document::decode;
use loom_runtime::model::{Trust, Value};
use loom_runtime::session::{Event, Input, Session};

const PAGE: &str = include_str!("fixtures/kept-rows.txt");
const TAP: u16 = 35;

struct Dice(u64);

impl Dice {
    fn below(&mut self, limit: i64) -> i64 {
        self.0 ^= self.0 << 13;
        self.0 ^= self.0 >> 7;
        self.0 ^= self.0 << 17;
        (self.0 % limit as u64) as i64
    }
}

fn write(session: &Session<'_>, value: Value, out: &mut String) {
    let values = session.values();
    match value {
        Value::List(range) => {
            out.push('[');
            for &item in values.list(range).unwrap() {
                write(session, item, out);
                out.push(',');
            }
            out.push(']');
        }
        Value::Record(id) => {
            let (keys, items) = values.record(id).unwrap();
            for (&key, &item) in keys.iter().zip(items) {
                *out += values.string(key).unwrap();
                out.push(':');
                write(session, item, out);
                out.push(' ');
            }
        }
        other => *out += &values.text(other).unwrap(),
    }
}

fn tree(session: &Session<'_>) -> Vec<String> {
    let line = |i: &loom_runtime::session::Instance| {
        let mut out = format!("{:?} {:?} {} {:?} {:?} ", i.identity, i.node, i.kind, i.parent, i.row_index);
        if let Some(key) = i.row_key {
            write(session, key, &mut out);
        }
        for property in i.properties.slice(session.properties()).unwrap() {
            out += &format!(" {} {:?} {:?} ", property.key, property.action, property.binding);
            write(session, property.value, &mut out);
        }
        out
    };
    session.instances().iter().map(line).collect()
}

fn play(data: &[u8], seed: u64, steps: usize) -> usize {
    let mut dice = Dice(seed * 0x9e37_79b9 + 1);
    let open = || Session::open(decode(data, DecodeProfile::Bundled).unwrap(), Trust::App).unwrap();
    let (mut kept, mut built) = (open(), open());
    let mut fresh = 100;
    let mut changes = 0;
    for step in 0..steps {
        let count = kept.lazy_rows(lists(&kept)[0]).unwrap().0 as i64;
        let at = dice.below(count.max(1));
        let (name, args): (&str, Vec<i64>) = match dice.below(16) {
            0 | 1 => {
                fresh += 1;
                ("insert", vec![at, fresh])
            }
            2 if count > 20 => ("remove", vec![at]),
            3 | 4 => ("move", vec![at, dice.below(count)]),
            5 => ("day", vec![at, dice.below(9)]),
            6 => ("tag", vec![at, dice.below(4)]),
            7 => ("tone", vec![dice.below(8)]),
            8 => ("turn", vec![at]),
            9 => ("word", vec![dice.below(8)]),
            10 => ("other", vec![dice.below(8)]),
            11 => ("again", vec![]),
            12 | 13 => {
                let list = dice.below(2) as usize;
                let start = dice.below(count) as u32;
                let end = (start + dice.below(12) as u32).min(count as u32);
                let retained: Vec<u32> = (0..dice.below(3)).map(|_| dice.below(count) as u32).collect();
                for session in [&mut kept, &mut built] {
                    let id = lists(session)[list];
                    session.step(&[Event::RowsWith(id, start..end, &retained)]).unwrap();
                }
                ("", vec![])
            }
            14 => {
                let taps = kept.instances().iter().enumerate().filter(|(_, i)| {
                    i.properties.slice(kept.properties()).unwrap().iter().any(|p| p.key == TAP)
                });
                let taps: Vec<_> = taps.map(|(at, _)| at as u32).collect();
                if !taps.is_empty() {
                    let instance = taps[dice.below(taps.len() as i64) as usize];
                    let event = Event::Activate { instance, property: TAP };
                    kept.step(std::slice::from_ref(&event)).unwrap();
                    built.step(&[event, Event::Refresh]).unwrap();
                }
                ("", vec![])
            }
            _ => ("patch", vec![at]),
        };
        if !name.is_empty() {
            let args: Vec<_> = args.into_iter().map(Input::Int).collect();
            kept.step(&[Event::Handler(name, &args)]).unwrap();
            built.step(&[Event::Handler(name, &args), Event::Refresh]).unwrap();
            changes += 1;
        }
        assert_eq!(tree(&kept), tree(&built), "seed {seed} step {step} {name}");
    }
    changes
}

fn lists(session: &Session<'_>) -> Vec<loom_runtime::identity::InstanceId> {
    let ids = session.instances().iter().map(|i| i.identity);
    ids.filter(|&id| session.lazy_rows(id).is_some()).collect()
}

#[test]
fn rows_kept_by_a_change_read_the_same_as_rows_built_again() {
    let data: Vec<_> = (0..PAGE.trim().len())
        .step_by(2)
        .map(|at| u8::from_str_radix(&PAGE[at..at + 2], 16).unwrap())
        .collect();
    let changes: usize = (0..12).map(|seed| play(&data, seed, 160)).sum();
    assert!(changes > 1000);
}
