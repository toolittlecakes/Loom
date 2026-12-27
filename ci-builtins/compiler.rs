
#[cfg(test)]
mod ci_builtins {
    use super::*;
    fn take<'a>(b: &mut &'a [u8], n: usize) -> &'a [u8] { let (x, y) = b.split_at(n); *b = y; x }
    fn len(b: &mut &[u8]) -> usize { u32::from_le_bytes(take(b, 4).try_into().unwrap()) as usize }
    fn text<'a>(b: &mut &'a [u8]) -> &'a str { let n = len(b); std::str::from_utf8(take(b, n)).unwrap() }
    fn read(b: &mut &[u8]) -> Value {
        match take(b, 1)[0] {
            0 => Value::Null, 1 => Value::Bool(take(b, 1)[0] != 0),
            2 => Value::Int(i64::from_le_bytes(take(b, 8).try_into().unwrap())), 3 => Value::Double(f64::from_le_bytes(take(b, 8).try_into().unwrap())),
            4 => Value::string(text(b)), 5 => { let n = len(b); Value::list((0..n).map(|_| read(b)).collect()) }
            _ => { let n = len(b); Value::Record(Record::from_pairs((0..n).map(|_| { let k = text(b); (Rc::from(k), read(b)) }).collect::<Vec<_>>())) }
        }
    }
    fn hex(s: &str) -> String { s.bytes().map(|b| format!("{b:02x}")).collect() }
    fn show(v: &Value) -> String {
        match v {
            Value::Null => "N".into(), Value::Bool(b) => format!("B{}", *b as u8), Value::Int(i) => format!("I{i}"),
            Value::Double(d) => if d.is_nan() { "Dnan".into() } else { format!("D{:x}", d.to_bits()) },
            Value::String(s) => format!("S{}", hex(s)), Value::List(l) => format!("L[{}]", l.iter().map(show).collect::<Vec<_>>().join(",")),
            Value::Record(r) => { let mut f: Vec<_> = r.iter().map(|(k, v)| format!("{}:{}", hex(k), show(v))).collect(); f.sort(); format!("R{{{}}}", f.join(",")) }
            other => format!("?{other:?}"),
        }
    }
    #[test]
    fn answers() {
        let Ok(dir) = std::env::var("CASES") else { return };
        use EachOp::*; const EACH: [EachOp; 13] = [Map, Filter, Sum, SortBy, Any, All, Count, Find, FindIndex, MinBy, MaxBy, Reduce, GroupBy];
        for (at, (name, op)) in crate::Builtin::ALL.iter().enumerate().take(113).map(|(i, &op)| (i, (op.name().to_string(), Ok(op)))).chain(EACH.iter().enumerate().map(|(i, &op)| (113 + i, (format!("{op:?}"), Err(op))))).collect::<Vec<_>>().iter() {
            let bytes = std::fs::read(format!("{dir}/{at}.cases")).unwrap();
            let mut b = &bytes[..];
            let mut out = format!("{name}\n");
            while !b.is_empty() {
                let n = take(&mut b, 1)[0];
                let slots: Vec<_> = (0..n).map(|_| read(&mut b)).collect();
                let code = (0..n as i32).map(Instr::Slot).chain(match op { Ok(op) => Some(Instr::Call(*op, n)), Err(op) => Some(Instr::Each(*op, 0, 0)) }).collect();
                let program = [Expr::new(vec![Instr::Local(if *op == Err(EachOp::Reduce) { 1 } else { 0 })])];
                let e = Expr::new(code);
                out += &std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| show(&eval(&e, &slots, &program, &mut 0)))).unwrap_or("PANIC".into());
                out.push('\n');
            }
            std::fs::write(format!("{dir}/{at}.compiler"), out).unwrap();
        }
    }
    #[test]
    fn speed() {
        let Ok(which) = std::env::var("SPEED") else { return };
        let rounds: usize = std::env::var("ROUNDS").unwrap().parse().unwrap();
        let (f, kind) = which.split_once('-').unwrap();
        let word = |i: i64| ["alpha", "Мама", "caf\u{e9}", "zebra", "row"][i as usize % 5].to_string() + &(i * 37 % 101).to_string();
        if f == "columns" || f == "clusters" {
            let text: String = (0..100).map(|i| match kind { "ascii" => format!("row \"number\" {}\r\n", i * 37 % 101), "texts" => format!("Мама \"мыла\" {}, ", i), _ => format!("👩\u{200d}💻 👍🏽 {i}") }).collect();
            for _ in 0..rounds { if f == "columns" { std::hint::black_box(crate::text::source_columns(std::hint::black_box(&text))); } else { std::hint::black_box(crate::text::clusters(std::hint::black_box(&text))); } }
            return;
        }
        let one = |i: i64| match kind { "ints" => Value::Int(i * 37 % 101), "doubles" => Value::Double((i * 37 % 101) as f64 + 0.5),
            "ascii" => Value::string(&format!("row number {}", i * 37 % 101)), "texts" => Value::string(&word(i)),
            _ => Value::Record(Record::from_pairs([(Rc::from("name"), Value::string(&word(i))), (Rc::from("id"), Value::Int(i))])) };
        let list = Value::list((0..100).map(one).collect());
        let by = Instr::Push(Value::string("name"));
        use crate::Builtin::*;
        let code = match f { "sort" if kind == "records" => vec![Instr::Slot(0), by, Instr::Call(Sort, 2)], "sort" => vec![Instr::Slot(0), Instr::Call(Sort, 1)],
            "sortBy" => vec![Instr::Slot(0), Instr::Each(EachOp::SortBy, 0, 0)], "groupBy" => vec![Instr::Slot(0), Instr::Each(EachOp::GroupBy, 0, 0)],
            "few" => vec![Instr::Slot(0), Instr::Call(Min, 1), Instr::Slot(0), Instr::Call(Max, 1)], "unique" => vec![Instr::Slot(0), Instr::Call(Unique, 1)],
            "contains" => vec![Instr::Slot(0), Instr::Push(one(-1)), Instr::Call(Contains, 2)], "filter" => vec![Instr::Slot(0), by, Instr::Push(Value::string("x")), Instr::Call(FilterEq, 3)],
            "count" => vec![Instr::Push(Value::string(&(0..100).map(|i| if kind == "ascii" { format!("row number {}\r\n", i * 37 % 101) } else { word(i) + " " }).collect::<String>())), Instr::Call(Count, 1)],
            "has" if kind == "lines" => vec![Instr::Push(Value::string(&(0..100).map(|i| word(i) + "\n").collect::<String>())), Instr::Push(Value::string("Мама37")), Instr::Call(Contains, 2)],
            "has" => vec![Instr::Push(Value::string(&(0..100).map(|i| if kind == "ascii" { format!("row number {} ", i * 37 % 101) } else { word(i) + " " }).collect::<String>())),
                Instr::Push(Value::string(if kind == "ascii" { "number 27 " } else { "Мама" })), Instr::Call(Contains, 2)],
            "miss" => vec![Instr::Push(Value::string(&(0..100).map(|i| if kind == "ascii" { format!("row number {} ", i * 37 % 101) } else { word(i) + " " }).collect::<String>())),
                Instr::Push(Value::string("мир")), Instr::Call(Contains, 2)],
            "capitalize" => vec![Instr::Slot(0), Instr::Call(Join, 1), Instr::Call(Capitalize, 1)],
            _ => { let keys: Vec<Rc<str>> = if kind == "ascii" { ["title", "id", "name", "color"].map(Rc::from).to_vec() } else { ["title", "имя", "caf\u{e9}", "color"].map(Rc::from).to_vec() };
                vec![Instr::Push(Value::Int(1)), Instr::Push(Value::Int(2)), Instr::Push(Value::Int(3)), Instr::Push(Value::Int(4)), Instr::MakeRecord(keys.into())] } };
        let (e, program, slots) = (Expr::new(code), [Expr::new(vec![Instr::Local(0)])], [list]);
        let mut stack = Vec::new();
        for _ in 0..rounds { std::hint::black_box(eval_in(&e, std::hint::black_box(&slots), &[], &program, &mut 0, &mut stack)); }
    }
}
