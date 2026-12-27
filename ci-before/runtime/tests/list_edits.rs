#![forbid(unsafe_code)]
use loom_runtime::binary::DecodeProfile;
use loom_runtime::document::decode;
use loom_runtime::layout::box_model::Size;
use loom_runtime::layout::engine::TextAnswer;
use loom_runtime::layout::page::{PageLayout, TextHost, TextItem};
use loom_runtime::layout::tree::Kind;
use loom_runtime::model::Trust;
use loom_runtime::session::{Event, Input, Session};

const SWIFT: &str = include_str!("fixtures/list-edits.txt");
const VIEWPORT: Size = Size {
    width: 300.0,
    height: 400.0,
};

struct Cells;

impl TextHost for Cells {
    fn text(&mut self, item: TextItem<'_>, _: f64) -> TextAnswer {
        let count = item.text.encode_utf16().count();
        TextAnswer {
            size: Size {
                width: count as f64 * 8.0,
                height: 16.0,
            },
            reusable: true,
        }
    }

    fn image(&mut self, _: &str) -> Size {
        Size::default()
    }
}

fn bytes(hex: &str) -> Vec<u8> {
    let digits = (0..hex.len()).step_by(2);
    digits.map(|i| u8::from_str_radix(&hex[i..i + 2], 16).unwrap()).collect()
}

fn act(page: &mut PageLayout, session: &mut Session<'_>, step: &str) -> usize {
    let mut words = step.split(' ');
    match words.next().unwrap() {
        "scroll" => {
            page.scroll_by(page.root(), words.next().unwrap().parse().unwrap());
            2
        }
        "do" => {
            let name = words.next().unwrap();
            let args: Vec<_> =
                words.map(|w| w.parse().map_or(Input::Null, Input::Int)).collect();
            session.step(&[Event::Handler(name, &args)]).unwrap();
            1
        }
        "idle" => {
            session.step(&[]).unwrap();
            1
        }
        other => panic!("{other}"),
    }
}

#[test]
fn edited_and_scrolled_lists_stand_where_they_stand_in_swift() {
    let mut steps = 0;
    for part in SWIFT.split("page ").skip(1) {
        let mut lines = part.lines();
        let data = bytes(lines.next().unwrap());
        let mut open = None;
        for (at, line) in lines.enumerate() {
            let (step, want) = line.split_once(" = ").unwrap();
            let passes = if step == "open" {
                let document = decode(&data, DecodeProfile::Bundled).unwrap();
                let mut page = PageLayout::default();
                page.layout.scale = 2.0;
                page.row_keep = Some(4.0);
                open = Some((page, Session::open(document, Trust::App).unwrap()));
                2
            } else {
                let (page, session) = open.as_mut().unwrap();
                act(page, session, step)
            };
            let (page, session) = open.as_mut().unwrap();
            for _ in 0..passes {
                page.show(session, &mut Cells, VIEWPORT).unwrap();
            }
            let root = page.root();
            let groups = session.instances().iter().filter(|i| i.kind == Kind::Group as u8);
            let place = (page.layout.offset(root).y, page.layout.content(root).height);
            let seen = format!("{} {} {}", place.0, place.1, groups.count());
            assert_eq!(seen, want, "line {at}: {step}");
            steps += 1;
        }
    }
    assert_eq!(steps, 640);
}
