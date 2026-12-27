#![forbid(unsafe_code)]
use loom_runtime::binary::DecodeProfile;
use loom_runtime::display::{Effect, Grid, Scene, Stage, Step};
use loom_runtime::document::decode;
use loom_runtime::layout::box_model::Size;
use loom_runtime::layout::engine::TextAnswer;
use loom_runtime::layout::page::{PageLayout, TextHost, TextItem};
use loom_runtime::model::Trust;
use loom_runtime::session::Session;

const VIEWPORT: Size = Size { width: 300.0, height: 400.0 };
const COPIES: &str = "4c4f4f4d06001400072366663030303006636f70696573056375727665086475726174696f6e076f7061636974790773616d706c65640573696e63650474657874017905616c70686105636f6c6f7205636f756e7406636f756e74730773706163696e6707776569676874730723303066663030066c696e6561720141014202080203040506070809060a0b0c0d0e0f000000000002030005000005000a0003500b00032812000501480008000801060203020302051003040602030403040602030803100603060006000602030204666666666666f63f051103020602049a9999999999e93f049a9999999999e93f020302060205120513060203000314000000000100010000070000";
const STEPS: &str = "4c4f4f4d06000f00086475726174696f6e067265706561740573696e636504746578740574696d6573014101420143036f776e0773616d706c6564072366663030303006706172616d730178057363616c650405010203040504010a030404010c030d010e000000000004030004000005000a0003500b0003284800080003020203020604050605070500050806040300049a9999999999c93f04000000000000e03f04cdccccccccccec3f00030004000005090a0003500b000328480008010302020302060205060507001100040a0003500b0003281200050b480008020302080306020302030403020602030003140000000003000102030000070000";
const RETIMED: &str = "4c4f4f4d06001000056375727665086475726174696f6e0773616d706c65640573696e636504746578740179066c696e656172014101420723666630303030057363616c6501780874696d656c696e650466726f6d02746f0406010203040506060102030b040c02030d0501020e040f000000000003030004000005000a0003500b0003284800080005070302020302060205080509060203000314001100040a0003500b0003281200050a4800080105070302020602030203040302060203000314000000014800080202080305070304030003020302020001020000070000";
const FALL: &str = "4c4f4f4d06001e00072366663030303006636f70696573056375727665086475726174696f6e0466616c6c0773616d706c65640573696e63650777656967687473066c696e6561720561626f7665046261736505656e7465720566697273740966697273745469636b06676c797068730468656164066c656e677468046d6f7374047061746803706572057370616e730573706565640573746172740473746570047469636b0674726176656c01780179017a03060203040506070108120a0b040c0d0e0f101112131415161718191a000000000002030005000005000a0003500b000328120005014800080008010604060006000602030004000000000000e03f0603030004000000000000e03f04000000000000d03f0509049a9999999999e93f08020314030e04000000000000e03f04000000000000e03f030403020603051b051c051d04cdccccccccccec3f049a9999999999e93f0306060203020300032806010602049a9999999999b93f049a9999999999d93f060203060300049a9999999999a93f049a9999999999b93f049a9999999999b93f0378020302000000000100010000070000";

struct Cells;

impl TextHost for Cells {
    fn text(&mut self, _: TextItem<'_>, _: f64) -> TextAnswer {
        TextAnswer { size: Size { width: 40.0, height: 20.0 }, reusable: true }
    }

    fn image(&mut self, _: &str) -> Size {
        Size::default()
    }
}

#[derive(Debug, PartialEq)]
struct Drawn {
    text: String,
    copy: u8,
    offset: [f64; 2],
    opacity: f64,
    color: [f64; 4],
}

struct Player {
    top: f64,
    page: PageLayout,
    scene: Scene,
}

impl Player {
    fn new(hex: &str, top: f64, trust: Trust) -> Self {
        let bytes: Vec<u8> = (0..hex.len()).step_by(2).map(|i| u8::from_str_radix(&hex[i..i + 2], 16).unwrap()).collect();
        let mut session = match trust {
            Trust::App => Session::open(decode(&bytes, DecodeProfile::Bundled).unwrap(), trust).unwrap(),
            _ => Session::open_restricted(&bytes, trust, &[], &[]).unwrap(),
        };
        let mut page = PageLayout::default();
        page.show(&mut session, &mut Cells, VIEWPORT).unwrap();
        Self { top, page, scene: Scene::default() }
    }

    fn at(&mut self, stage: Stage) -> Vec<Drawn> {
        self.page.scene_at(stage, VIEWPORT, Grid::default(), &mut self.scene);
        let mut groups: Vec<(u32, [f64; 2], f64)> = Vec::new();
        let mut drawn = Vec::new();
        for (at, command) in self.scene.commands.iter().enumerate() {
            groups.retain(|group| group.0 as usize > at);
            match command.step {
                Step::Group { effect: Effect::Transform(t), end } => groups.push((end, [t.tx, t.ty], 1.0)),
                Step::Group { effect: Effect::Opacity(opacity), end } => groups.push((end, [0.0; 2], opacity)),
                Step::Letters { text, copy, frame, color, .. } => drawn.push(Drawn {
                    text: self.scene.letters[text as usize].to_string(),
                    copy,
                    offset: groups.iter().fold([0.0, frame.y - self.top], |sum, group| [sum[0] + group.1[0], sum[1] + group.1[1]]),
                    opacity: groups.iter().map(|group| group.2).product(),
                    color,
                }),
                _ => {}
            }
        }
        drawn
    }

    fn texts(&mut self, time: f64) -> Vec<String> {
        self.at(Stage::at(time)).into_iter().map(|drawn| drawn.text).collect()
    }
}

fn near(value: f64, wanted: f64) {
    assert!((value - wanted).abs() < 1e-9, "{value} instead of {wanted}");
}

#[test]
fn a_letter_and_its_copies_follow_the_sampled_tracks() {
    let mut player = Player::new(COPIES, 190.0, Trust::App);
    assert_eq!(player.texts(1.25), ["A", "A"]);
    let drawn = player.at(Stage::at(1.75));
    let [head, copy] = &drawn[..] else { panic!("{drawn:?}") };
    assert_eq!((head.text.as_str(), head.copy, copy.text.as_str(), copy.copy), ("B", 0, "B", 1));
    near(head.offset[1], 7.5);
    near(head.opacity, 0.8);
    near(copy.offset[1] - head.offset[1], -7.0);
    near(copy.opacity, 1.0);
    assert_eq!((head.color, copy.color), ([1.0, 0.0, 0.0, 1.0], [0.0, 1.0, 0.0, 1.0]));
    assert!(player.scene.missing.is_empty());
    assert!(player.texts(2.01).is_empty());
}

#[test]
fn copies_need_a_trusted_page() {
    let mut player = Player::new(COPIES, 190.0, Trust::Untrusted);
    let drawn = player.at(Stage::at(1.75));
    assert_eq!(drawn.len(), 1);
    near(drawn[0].opacity, 0.8);
}

#[test]
fn letters_change_at_their_times_and_wake_the_page_only_then() {
    let mut player = Player::new(STEPS, 170.0, Trust::App);
    assert_eq!(player.texts(1.0), ["A", "A"]);
    assert_eq!(player.texts(1.1), ["A", "A"]);
    assert_eq!(player.texts(1.3), ["B", "A"]);
    assert_eq!(player.texts(1.95), ["C", "B"]);
    assert!(player.texts(2.6).is_empty());
    near(player.scene.wake.unwrap(), 0.3);
    assert_eq!(player.texts(3.05), ["A"]);
    near(player.scene.wake.unwrap(), 0.15);
    let calm = Stage { reduces_motion: true, ..Stage::at(3.05) };
    assert!(player.at(calm).is_empty());
}

#[test]
fn parameters_for_a_control_keep_the_other_tracks_moving() {
    let mut player = Player::new(STEPS, 170.0, Trust::App);
    player.at(Stage::at(1.5));
    assert_eq!(player.scene.missing.len(), 1);
    let element = player.scene.missing[0].0;
    assert!(player.page.only_drives_control(element));
    let moved = player.scene.commands.iter().any(|command| {
        command.element == element && matches!(command.step, Step::Group { effect: Effect::Transform(t), .. } if (t.tx - 5.0).abs() < 1e-9)
    });
    assert!(moved);
}

#[test]
fn a_timeline_above_retimes_sampled_tracks_until_it_ends() {
    let mut player = Player::new(RETIMED, 176.0, Trust::App);
    let halfway = player.at(Stage::at(1.5));
    assert_eq!(halfway[0].text, "A");
    near(halfway[0].offset[1], 2.5);
    let turn = player.scene.commands.iter().find_map(|command| match command.step {
        Step::Group { effect: Effect::Transform(t), .. } if t.a != 1.0 => Some(t),
        _ => None,
    });
    let turn = turn.unwrap();
    near(turn.a, 1.5);
    near(turn.tx, 150.0 - 1.5 * 150.0 + 2.5);
    let later = player.at(Stage::at(2.5));
    assert_eq!(later[0].text, "B");
    near(later[0].offset[1], 7.5);
    assert!(player.texts(3.1).is_empty());
    assert_eq!(player.scene.wake, None);
}

#[test]
fn the_media_clock_moves_the_start_of_a_track() {
    let mut player = Player::new(COPIES, 190.0, Trust::App);
    let stage = Stage { media_offset: -1000.0, ..Stage::at(1001.75) };
    assert_eq!(player.at(stage)[0].text, "B");
    assert!(Player::new(COPIES, 190.0, Trust::App).at(Stage::at(1001.75)).is_empty());
}

#[test]
fn a_fall_becomes_the_tracks_its_parameters_describe() {
    let mut player = Player::new(FALL, 190.0, Trust::App);
    let (start, fall, travel, length) = (0.05, 0.5, 60.0, 0.8);
    for (time, glyph) in [(0.1, "x"), (0.2, "y"), (3.0 * 0.1, "z"), (0.4, "")] {
        let u: f64 = (time - start) / fall;
        let path = 1.0 + (u - 1.0).powi(3);
        let trail = 3.0 * (u - 1.0).powi(2) * travel / fall;
        let count = if trail > 10.0 { (2.0 + (trail / 20.0).floor()).min(3.0) } else { 1.0 };
        let entered = (u / 0.5).min(1.0);
        let drawn = player.at(Stage::at(1.0 + time / length * length + 1e-12));
        if glyph.is_empty() {
            assert!(drawn.is_empty());
            continue;
        }
        assert_eq!(drawn[0].text, glyph);
        let close = |value: f64, wanted: f64| assert!((value - wanted).abs() < 1e-6, "{value} instead of {wanted} at {time}");
        close(drawn[0].offset[1], travel * (path - 1.0) + 7.0);
        close(drawn[0].opacity, entered * 0.9);
        assert_eq!(count, 3.0);
        close(drawn[1].offset[1] - drawn[0].offset[1], -trail / 2.0);
        close(drawn[1].opacity, entered * 0.5);
        assert_eq!(drawn.len(), 2);
    }
}
