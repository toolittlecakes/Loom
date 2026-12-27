#![forbid(unsafe_code)]
use loom_runtime::{
    access::AccessHost,
    controls::{Point, batch::{Input as Touch, TimedInput}},
    display::{Effect, Step},
    layout::{box_model::Size, engine::TextAnswer, page::{TextHost, TextItem}},
    model::Trust,
    page::{Page, Snapshot, Surface},
    session::{Event, Input},
};

struct Host;

impl AccessHost for Host {}
impl TextHost for Host {
    fn text(&mut self, _: TextItem<'_>, _: f64) -> TextAnswer {
        TextAnswer { size: Size::default(), reusable: true }
    }

    fn image(&mut self, _: &str) -> Size {
        Size::default()
    }
}

fn leaning(shown: &Snapshot<'_, '_>) -> Vec<[f64; 3]> {
    let scene = shown.display.drawing().unwrap();
    let turns = scene.commands.iter().filter_map(|command| match command.step {
        Step::Group { effect: effect @ (Effect::Transform(_) | Effect::Project { .. }), .. } => scene.flat_turn(effect),
        _ => None,
    });
    turns.map(|t| [t.tx, t.ty, t.a]).collect()
}

#[test]
fn a_card_follows_the_pointer_and_a_roll_and_rests_without_them() {
    let hex = include_str!("fixtures/pointer-tilt.txt").trim();
    let digits = (0..hex.len()).step_by(2);
    let data: Vec<u8> = digits.map(|i| u8::from_str_radix(&hex[i..i + 2], 16).unwrap()).collect();
    let mut surface = Surface { viewport: Size { width: 100., height: 100. }, ..Surface::default() };
    let mut page = Page::open_bytes(&data, Trust::App, &[], &[], surface, &mut Host).unwrap();
    assert!(leaning(&page.snapshot().unwrap()).is_empty());
    let mut point = |page: &mut Page<'_>, x, y, surface| {
        let event = Touch::Hover { point: Point { x, y }, leave_local: None, content_changed: false };
        let (shown, _) = page
            .step_inputs(&[], &[TimedInput { time: 1., event }], surface, &mut Host, |_, _, _| unreachable!())
            .unwrap();
        assert!(shown.moves_on);
    };
    point(&mut page, 75., 25., surface);
    for _ in 0..200 {
        surface.now += 1. / 60.;
        page.step(&[], &[], surface, &mut Host).unwrap();
    }
    let shown = page.snapshot().unwrap();
    assert!(!shown.moves_on);
    assert_eq!(leaning(&shown)[0], [5., -5., 1.]);
    point(&mut page, 150., 25., surface);
    for _ in 0..200 {
        surface.now += 1. / 60.;
        page.step(&[], &[], surface, &mut Host).unwrap();
    }
    assert!(leaning(&page.snapshot().unwrap()).is_empty());
    let rolled = page.step(&[Event::Handler("roll", &[Input::Double(0.5)])], &[], surface, &mut Host).unwrap();
    let turns = leaning(&rolled);
    assert_eq!(turns.len(), 1);
    assert!((turns[0][2] - 0.5_f64.cos()).abs() < 1e-9);
}
