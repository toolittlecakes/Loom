#![forbid(unsafe_code)]
use loom_runtime::binary::DecodeProfile;
use loom_runtime::display::{Grid, Scene, Stage};
use loom_runtime::document::decode;
use loom_runtime::layout::box_model::Size;
use loom_runtime::layout::engine::TextAnswer;
use loom_runtime::layout::page::{PageLayout, TextHost, TextItem};
use loom_runtime::layout::tree::Kind;
use loom_runtime::model::Trust;
use loom_runtime::session::{Event, Input, Session};

const PAGE: &str = include_str!("fixtures/moving-rows.txt");
const VIEWPORT: Size = Size { width: 300.0, height: 400.0 };

struct Cells;

impl TextHost for Cells {
    fn text(&mut self, item: TextItem<'_>, _: f64) -> TextAnswer {
        let size = Size { width: item.text.len() as f64 * 8.0, height: 16.0 };
        TextAnswer { size, reusable: true }
    }

    fn image(&mut self, _: &str) -> Size {
        Size::default()
    }
}

struct Dice(u64);

impl Dice {
    fn below(&mut self, limit: i64) -> i64 {
        self.0 ^= self.0 << 13;
        self.0 ^= self.0 >> 7;
        self.0 ^= self.0 << 17;
        (self.0 % limit as u64) as i64
    }
}

fn agrees(page: &PageLayout, session: &Session<'_>, place: &str) {
    let instances = session.instances();
    let mut seen = std::collections::HashSet::new();
    for (index, instance) in instances.iter().enumerate() {
        let e = page.element(index).unwrap();
        assert!(seen.insert(e), "{place}: element {e} stands for two instances");
        let tree = &page.layout.tree;
        assert_eq!(tree.n(e).kind as u8, instance.kind, "{place}");
        let parent = instance.parent.map(|parent| page.element(parent as usize).unwrap());
        assert_eq!(parent, page.layout.tree.n(e).parent.ne(&u32::MAX).then_some(tree.n(e).parent), "{place}");
    }
    let children = instances.iter().enumerate().map(|(at, _)| page.layout.tree.children(page.element(at).unwrap()).len());
    assert_eq!(children.sum::<usize>() + 1, instances.len(), "{place}");
}

fn play(data: &[u8], seed: u64, steps: usize) {
    let mut dice = Dice(seed * 0x9e37_79b9 + 1);
    let mut session = Session::open(decode(data, DecodeProfile::Bundled).unwrap(), Trust::App).unwrap();
    let mut page = PageLayout::default();
    page.layout.scale = 2.0;
    page.row_keep = Some([0.0, 4.0, 200.0][seed as usize % 3]);
    let mut scene = Scene::default();
    page.show(&mut session, &mut Cells, VIEWPORT).unwrap();
    let (mut count, mut fresh, mut time) = (300, 1000, 0.0);
    let mut way = -1.0;
    for step in 0..steps {
        let name = match dice.below(12) {
            0 => {
                let at = dice.below(count + 1);
                session.step(&[Event::Handler("insert", &[Input::Int(at), Input::Int(fresh)])]).unwrap();
                fresh += 1;
                count += 1;
                "insert"
            }
            1 | 2 if count > 40 => {
                let name = ["remove", "drop"][dice.below(2) as usize];
                session.step(&[Event::Handler(name, &[Input::Int(dice.below(count))])]).unwrap();
                count -= 1;
                name
            }
            3 => {
                let (from, to) = (dice.below(count), dice.below(count));
                session.step(&[Event::Handler("move", &[Input::Int(from), Input::Int(to)])]).unwrap();
                "move"
            }
            4 => {
                session.step(&[Event::Handler("patch", &[Input::Int(dice.below(count))])]).unwrap();
                "patch"
            }
            5 => {
                session.step(&[Event::Handler("tone", &[Input::Int(dice.below(count))])]).unwrap();
                "tone"
            }
            _ => "scroll",
        };
        if dice.below(20) == 0 {
            way = -way;
        }
        let scroll = (0..session.instances().len())
            .map(|at| page.element(at).unwrap())
            .find(|&e| page.layout.tree.n(e).kind == Kind::Scroll)
            .unwrap();
        page.follow_scroll(scroll, way * (dice.below(8) * 21) as f64);
        page.show(&mut session, &mut Cells, VIEWPORT).unwrap();
        let place = format!("seed {seed} step {step} {name}");
        agrees(&page, &session, &place);
        time += 1.0 / 60.0;
        page.scene_at(Stage::at(time), VIEWPORT, Grid::default(), &mut scene);
        assert!(scene.is_complete(), "{place}");
    }
}

#[test]
fn rows_that_come_leave_and_move_while_scrolling_keep_their_elements() {
    let hex = PAGE.trim();
    let data: Vec<_> = (0..hex.len()).step_by(2).map(|i| u8::from_str_radix(&hex[i..i + 2], 16).unwrap()).collect();
    for seed in 1..=24 {
        play(&data, seed, 400);
    }
}
