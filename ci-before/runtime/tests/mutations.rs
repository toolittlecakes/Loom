#![forbid(unsafe_code)]

use loom_runtime::{
    binary::DecodeProfile,
    document::decode,
    model::{SlotId, Trust},
    session::{Event, Input, Session},
    values::Error,
};

const ACTION_PAGE: &str = "4c4f4f4d04000300017804646f6e650001010500000201010001000502010100000101030002000100230300000000000700";

fn bytes(seed: &str) -> Vec<u8> {
    (0..seed.len())
        .step_by(2)
        .map(|i| u8::from_str_radix(&seed[i..i + 2], 16).unwrap())
        .collect()
}

fn exercise(data: &[u8], profile: DecodeProfile) -> bool {
    let Ok(document) = decode(data, profile) else {
        return false;
    };
    let Ok(mut page) = Session::open(document, Trust::App) else {
        return false;
    };
    drive(&mut page);
    true
}

fn drive(page: &mut Session<'_>) {
    let action = page
        .instances()
        .iter()
        .enumerate()
        .find_map(|(index, instance)| {
            instance
                .properties
                .slice(page.properties())?
                .iter()
                .find(|p| p.action.is_some())
                .map(|p| Event::Activate {
                    instance: index as u32,
                    property: p.key,
                })
        });
    let mut step = |events: &[Event<'_>]| {
        assert_ne!(page.step(events), Err(Error::PageFault));
    };
    if let Some(event) = action {
        step(&[event]);
    }
    step(&[Event::Handler("go", &[]), Event::Clock(1.0)]);
    step(&[Event::Set(SlotId(0), Input::Int(-1))]);
    step(&[Event::Set(
        SlotId(0),
        Input::List(&[Input::Text("é"), Input::Int(i64::MAX)]),
    )]);
    step(&[Event::Refresh]);
}

#[test]
fn mutate_swift_programs_and_drive_surviving_actions_and_expressions() {
    let seeds = [
        ACTION_PAGE,
        "4c4f4f4d0a000200017800000101030200010801000003000609120b0701000003060607090101000103000100010000000000070000",
        "4c4f4f4d06000500057461626c6501610162036b6579010202030001010800030203040002010100020200030400030300010001010010000227010028010101000000000101020000070000",
        "4c4f4f4d0700080005746f74616c04726f7773046974656d016e07656e61626c6564047365656e02676f01010400040103000206020302030403080003000501000f02010009010101000300010003040302000003060600010200030100000302060001000312010100010000010003140200030205010102010101010201020304010103010d09010a00020a00030000040000050101060201010b010107050208040403030c000900010100000a0d0b0406030c0d0e0103000100010000000107000000070000",
    ];
    let mut accepted = 0;
    let mut attempts = 0;
    let mut restricted = 0;
    for seed in seeds {
        let mut data = bytes(seed);
        assert!(exercise(&data, DecodeProfile::Standard));
        for i in 0..data.len() {
            let original = data[i];
            for mask in [1, 2, 4, 8, 16, 32, 64, 128, 255] {
                data[i] = original ^ mask;
                if let Ok(mut page) = Session::open_restricted(&data, Trust::Untrusted, &[], &[]) {
                    restricted += 1;
                    drive(&mut page);
                }
                for profile in [DecodeProfile::Standard, DecodeProfile::Bundled] {
                    attempts += 1;
                    accepted += usize::from(exercise(&data, profile));
                }
            }
            data[i] = original;
        }
    }
    assert!(accepted > 100);
    assert!(restricted > 100);
    eprintln!("{restricted} opened with restricted trust");
    eprintln!("{accepted} opened in {attempts} mutations");
}

#[test]
fn exercise_truncated_and_mutated_page_bundles() {
    let mut paths = Vec::new();
    if let Some(dir) = std::env::var_os("LOOM_MUTATION_CORPUS") {
        for item in std::fs::read_dir(dir).unwrap() {
            let path = item.unwrap().path().join("page.loomb");
            if path.is_file() {
                paths.push(path);
            }
        }
        assert!(!paths.is_empty());
    }
    let inputs = std::iter::once(bytes(ACTION_PAGE))
        .chain(paths.into_iter().map(|p| std::fs::read(p).unwrap()));
    let mut app = 0;
    let mut untrusted = 0;
    let mut attempts = 0;
    for mut bytes in inputs {
        if bytes.is_empty() {
            continue;
        }
        let mut state = bytes.len() as u64;
        for trial in 0..256 {
            state = state.wrapping_mul(6364136223846793005).wrapping_add(1);
            let offset = (state >> 24) as usize % bytes.len();
            let old = bytes[offset];
            let end = match trial % 4 {
                0 => offset,
                1 => {
                    bytes[offset] ^= 1 << ((state >> 16) % 8);
                    bytes.len()
                }
                2 => {
                    bytes[offset] = if old == 255 { 0 } else { 255 };
                    bytes.len()
                }
                _ => {
                    bytes[offset] = if old == 0 { 128 } else { 0 };
                    bytes.len()
                }
            };
            let data = &bytes[..end];
            attempts += 1;
            if let Ok(mut page) = Session::open_restricted(data, Trust::Untrusted, &[], &[]) {
                untrusted += 1;
                drive(&mut page);
            }
            app += usize::from(exercise(data, DecodeProfile::Bundled));
            bytes[offset] = old;
        }
    }
    assert!(app > 0 && untrusted > 0);
    eprintln!("{attempts} inputs, {app} bundled and {untrusted} untrusted opened");
}
