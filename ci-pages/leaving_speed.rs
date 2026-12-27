use loom_runtime::{
    layout::{box_model::Size, engine::TextAnswer, page::{TextHost, TextItem}},
    model::{SlotId, Trust},
    page::{Page, Surface},
    session::{Event, Input},
};
use std::time::Instant;

struct Room;
impl loom_runtime::access::AccessHost for Room {}
impl TextHost for Room {
    fn text(&mut self, _: TextItem<'_>, _: f64) -> TextAnswer {
        TextAnswer { size: Size { width: 10., height: 16. }, reusable: true }
    }
    fn image(&mut self, _: &str) -> Size {
        Size::default()
    }
}

fn compiled(source: &str) -> Vec<u8> {
    use loom_compiler::{Options, libraries::Libraries};
    loom_compiler::compile(
        source,
        &Options {
            trust: loom_compiler::Trust::App,
            prelude: None,
            libraries: &Libraries::standard(),
            resolver: None,
            source_id: None,
            lints: false,
            pixels: false,
        },
    ).unwrap().document.encoded().unwrap()
}

#[test]
fn leaving_speed() {
    let row = r##"HStack { Rect().fill("#cc6633").frame(width: 20, height: 2) }.frame(width: 90, height: 2)"##;
    for (name, body) in [
        ("rows replaced", format!("VStack(spacing: 0) {{ for i in range(n * 300, n * 300 + 300) key i {{ {row} }} }}")),
        ("branches swapped", format!("ZStack {{ if n % 2 == 0 {{ for i in range(300) {{ {row} }} }}\nif n % 2 == 1 {{ for i in range(300) {{ {row} }} }} }}")),
        ("quick swaps", format!("ZStack {{ if n % 2 == 0 {{ for i in range(300) {{ {row} }} }}\nif n % 2 == 1 {{ for i in range(300) {{ {row} }} }} }}")),
        ("a mark in each row", format!("VStack(spacing: 0) {{ for i in range(300) {{ HStack {{ Rect().fill(\"#cc6633\").frame(width: 20, height: 2)\nif n % 2 == 0 {{ Rect().fill(\"#003399\").frame(width: 9, height: 2) }}\nif n % 2 == 1 {{ Rect().fill(\"#33cc66\").frame(width: 9, height: 2) }} }} }} }}")),
        ("one view swapped", format!("ZStack {{ for i in range(300) {{ {row} }}\nif n % 2 == 0 {{ {row} }}\nif n % 2 == 1 {{ {row} }} }}")),
        ("every second row", format!("VStack(spacing: 0) {{ for i in range(300 / (n % 2 + 1)) key i * (n % 2 + 1) {{ {row} }} }}")),
        ("quick every second row", format!("VStack(spacing: 0) {{ for i in range(n % 3 == 0 ? 300 : n % 3 == 1 ? 150 : 75) key i * (n % 3 == 0 ? 1 : n % 3 == 1 ? 2 : 4) {{ {row} }} }}")),
        ("nothing leaves", format!("ZStack {{ for i in range(300) {{ {row} }}\nRect().fill(n % 2 == 0 ? \"#000000\" : \"#ffffff\").frame(width: 9, height: 9) }}")),
    ] {
        let bytes = compiled(&format!("meta structuralAnimation = 0.2\nstate n = 0\n{body}\n"));
        let mut surface = Surface { viewport: Size { width: 100., height: 700. }, now: 0., ..Surface::default() };
        let mut page = Page::open_bytes(&bytes, Trust::App, &[], &[], surface, &mut Room).unwrap();
        let _ = page.step(&[], &[], surface, &mut Room).unwrap();
        let (mut first, mut next, mut left) = (Vec::new(), Vec::new(), 0);
        for n in 1..150 {
            if !name.starts_with("quick") {
                surface.now += 1.;
                let _ = page.step(&[], &[], surface, &mut Room).unwrap();
                surface.now += 1.;
            }
            let start = Instant::now();
            let snap = page.step(&[Event::Set(SlotId(0), Input::Int(n))], &[], surface, &mut Room).unwrap();
            left = snap.display.drawing().map_or(0, |scene| scene.exits.samples.len());
            drop(snap);
            first.push(start.elapsed().as_secs_f64() * 1e6);
            surface.now += 0.05;
            let start = Instant::now();
            let _ = page.step(&[], &[], surface, &mut Room).unwrap();
            next.push(start.elapsed().as_secs_f64() * 1e6);
        }
        for times in [&mut first, &mut next] {
            times.sort_by(f64::total_cmp);
        }
        println!("SPEED {name}: first {:.1} next {:.1} us, {left} leave", first[75], next[75]);
    }
}

#[test]
fn scrolling_speed() {
    use loom_runtime::{binary::DecodeProfile, display::{Display, Grid, Stage}, document::decode, layout::{page::PageLayout, tree::Kind}, session::Session};
    let bytes = compiled(r##"meta structuralAnimation = 0.2
ScrollView { List(spacing: 0) { for i in range(4000) key i { VStack(spacing: 0) { if i % 2 == 0 { Rect().fill("#cc6633").frame(width: 20, height: 4) }
if i % 3 == 0 { Rect().fill("#003399").frame(width: 9, height: 4) }
Rect().fill("#33cc66").frame(width: 30, height: 4) }.frame(width: 90, height: 14) } } }.frame(width: 100, height: 700)
"##);
    let mut session = Session::open(decode(&bytes, DecodeProfile::Bundled).unwrap(), Trust::App).unwrap();
    let (mut page, mut display) = (PageLayout::default(), Display::default());
    let size = Size { width: 100., height: 700. };
    page.show(&mut session, &mut Room, size).unwrap();
    page.display_at(Stage::at(0.), size, Grid::default(), &mut display);
    let scroll = page.layout.tree.nodes.iter().position(|n| n.kind == Kind::Scroll).unwrap() as u32;
    let mut times = Vec::new();
    for n in 1..150 {
        assert!(page.scroll_by(scroll, 300.));
        let start = Instant::now();
        page.show(&mut session, &mut Room, size).unwrap();
        page.display_at(Stage::at(n as f64), size, Grid::default(), &mut display);
        times.push(start.elapsed().as_secs_f64() * 1e6);
    }
    times.sort_by(f64::total_cmp);
    println!("SPEED a list that scrolls: first {:.1} next 0.0 us", times[75]);
}
