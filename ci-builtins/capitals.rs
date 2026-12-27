#[test]
fn swift_capitals() {
    let read = |hex: &str| hex.split('.').map(|x| char::from_u32(u32::from_str_radix(x, 16).unwrap()).unwrap()).collect::<String>();
    let (mut count, mut bad) = (0, 0);
    let mut check = |text: String, expected: String| {
        count += 1;
        let found = loom_strings::capitalized(&text);
        if found != expected { bad += 1; if bad < 20 { println!("CAPITAL {text:?} swift {expected:?} rust {found:?}"); } }
    };
    for line in std::fs::read_to_string("../../all.out").unwrap().lines() {
        let mut parts = line.split(' ');
        let c = char::from_u32(u32::from_str_radix(parts.next().unwrap(), 16).unwrap()).unwrap();
        let texts = [format!("{c}"), format!("{c}bc"), format!("a{c}bc"), format!("a {c}b"), format!("B{c}"), format!("a{c}\u{301}b"), format!("a1{c}b")];
        for (text, part) in texts.into_iter().zip(parts) { check(text, read(part)); }
    }
    for line in std::fs::read_to_string("../../triples.out").unwrap().lines() {
        let (text, expected) = line.split_once(' ').unwrap();
        check(read(text), read(expected));
    }
    println!("CAPITALS {bad} of {count} differ");
}
