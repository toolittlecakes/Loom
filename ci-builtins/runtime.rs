
#[cfg(test)]
mod ci_builtins {
    use crate::{binary::Constants, model::Value, session::Input, values::{Arena, Values}};
    fn take(b: &mut &'static [u8], n: usize) -> &'static [u8] { let (x, y) = b.split_at(n); *b = y; x }
    fn len(b: &mut &'static [u8]) -> usize { u32::from_le_bytes(take(b, 4).try_into().unwrap()) as usize }
    fn text(b: &mut &'static [u8]) -> &'static str { let n = len(b); std::str::from_utf8(take(b, n)).unwrap() }
    fn read(b: &mut &'static [u8]) -> Input<'static> {
        match take(b, 1)[0] {
            0 => Input::Null, 1 => Input::Bool(take(b, 1)[0] != 0),
            2 => Input::Int(i64::from_le_bytes(take(b, 8).try_into().unwrap())), 3 => Input::Double(f64::from_le_bytes(take(b, 8).try_into().unwrap())),
            4 => Input::Text(text(b)), 5 => { let n = len(b); Input::List(Vec::leak((0..n).map(|_| read(b)).collect())) }
            _ => { let n = len(b); Input::Record(Vec::leak((0..n).map(|_| { let k = text(b); (k, read(b)) }).collect())) }
        }
    }
    fn hex(s: &str) -> std::string::String { s.bytes().map(|b| format!("{b:02x}")).collect() }
    fn show(v: Values<'_>, x: Value) -> std::string::String {
        match x {
            Value::Null => "N".into(), Value::Bool(b) => format!("B{}", b as u8), Value::Int(i) => format!("I{i}"),
            Value::Double(d) => if d.is_nan() { "Dnan".into() } else { format!("D{:x}", d.to_bits()) },
            Value::String(s) => format!("S{}", hex(v.string(s).unwrap())),
            Value::List(l) => format!("L[{}]", v.list(l).unwrap().iter().map(|&x| show(v, x)).collect::<Vec<_>>().join(",")),
            Value::Record(r) => { let (k, x) = v.record(r).unwrap();
                let mut f: Vec<_> = k.iter().zip(x).map(|(&k, &x)| format!("{}:{}", hex(v.string(k).unwrap()), show(v, x))).collect(); f.sort(); format!("R{{{}}}", f.join(",")) }
            Value::Spans(_) => format!("P{}", hex(&v.text(x).unwrap())),
        }
    }
    #[test]
    fn answers() {
        let Ok(dir) = std::env::var("CASES") else { return };
        for op in 0..113u8 {
            let mut b: &'static [u8] = Vec::leak(std::fs::read(format!("{dir}/{op}.cases")).unwrap());
            let mut out = format!("{op}\n");
            while !b.is_empty() {
                let n = take(&mut b, 1)[0];
                let inputs: Vec<_> = (0..n).map(|_| read(&mut b)).collect();
                out += &std::panic::catch_unwind(|| {
                    let (constants, mut arena) = (Constants::default(), Arena::default());
                    let args: Vec<_> = inputs.iter().map(|i| i.value(&constants, &mut arena).unwrap()).collect();
                    match crate::builtin_table::call(&constants, &mut arena, op, &args) {
                        Ok(v) => show(Values { constants: &constants, arena: &arena }, v), Err(e) => format!("E{e:?}"),
                    }
                }).unwrap_or("PANIC".into());
                out.push('\n');
            }
            std::fs::write(format!("{dir}/{op}.runtime"), out).unwrap();
        }
    }
    #[test]
    fn speed() {
        let Ok(which) = std::env::var("RSPEED") else { return };
        let rounds: usize = std::env::var("ROUNDS").unwrap().parse().unwrap();
        let (f, kind) = which.split_once('-').unwrap();
        let word = |i: i64| match kind { "russian" => format!("Привет {i}, как дела? "), "lines" => format!("Привет {i}, как дела?\n"), "thai" => format!("น้ำใจ ที่นี่ {i} "), "emoji" => format!("👩\u{200d}💻 да 👍🏽 {i} "), "ascii" => format!("hello World {i}, it is "), "marks" => format!("cafe\u{301} é {i} "), _ => format!("क्षत्रिय नमस्ते {i} ") };
        if f == "json" {
            for _ in 0..rounds {
                let (constants, mut arena) = (Constants::default(), Arena::default());
                let names: &[&str] = if kind == "small" { &["author", "id", "text"] } else { &["authorName", "chat_id", "text2"] };
                let keys: Vec<_> = names.iter().map(|n| match arena.push_text(n).unwrap() { Value::String(id) => id, _ => panic!() }).collect();
                let word = arena.push_text("hello").unwrap();
                let rows: Vec<_> = (0..100).map(|i| arena.record(&constants, &keys, &[word, Value::Int(i), word]).unwrap()).collect();
                let list = arena.list(&rows).unwrap();
                std::hint::black_box(crate::builtin_table::call(&constants, &mut arena, 63, &[list])).ok();
            }
            return;
        }
        let text: std::string::String = (0..40).map(word).collect();
        let part = match f { "miss" => "мир", _ => match kind { "russian" | "lines" => "39, как", "thai" => "39 ", "emoji" => "👍🏽 39", "marks" => "é 39", _ => "39 " } };
        let op = match f { "count" => 0, "miss" | "has" => 11, "reverse" => 20, "trim" => 24, "capitalize" => 105, "percent" => 108, "substring" => 31, _ => 74 };
        for _ in 0..rounds {
            let (constants, mut arena) = (Constants::default(), Arena::default());
            let text = arena.push_text(std::hint::black_box(&text)).unwrap();
            let args = match op { 0 | 20 | 24 | 105 | 108 => vec![text], 31 => vec![text, Value::Int(3), Value::Int(60)], _ => vec![text, arena.push_text(part).unwrap()] };
            std::hint::black_box(crate::builtin_table::call(&constants, &mut arena, op, &args)).ok();
        }
    }
}
