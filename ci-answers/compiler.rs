
#[cfg(test)]
mod ci_answers {
    use super::*;
    use crate::Builtin::*;
    const OPS: [BinaryOp; 14] = { use BinaryOp::*; [Add, Sub, Mul, Div, Mod, Eq, Ne, Lt, Le, Gt, Ge, And, Or, Coalesce] };
    const FNS: [crate::Builtin; 10] = [Abs, Round, Floor, Ceil, Sin, Cos, Tan, Atan2, Pow, Sqrt];
    const TEXTS: [&str; 8] = ["", "2", "-3", "2.5", "9007199254740993", "nan", "inf", "x"];
    fn read(b: &[u8]) -> Value {
        let n = u64::from_le_bytes(b[1..].try_into().unwrap());
        match b[0] { 0 => Value::Null, 1 => Value::Bool(n != 0), 2 => Value::Int(n as i64), 4 => Value::string(TEXTS[n as usize]), 5 => Value::list(vec![Value::Int(1)]), _ => Value::Double(f64::from_bits(n)) }
    }
    #[test]
    fn answers() {
        let Ok(path) = std::env::var("CASES") else { return };
        let mut out = Vec::new();
        for c in std::fs::read(path).unwrap().chunks_exact(19) {
            let slots = [read(&c[1..10]), read(&c[10..])];
            let op = c[0] as usize;
            let code = if op < 14 { vec![Instr::Slot(0), Instr::Slot(1), Instr::Binary(OPS[op])] }
                else if op == 14 { vec![Instr::Slot(0), Instr::Unary(UnaryOp::Neg)] }
                else if op == 22 || op == 23 { vec![Instr::Slot(0), Instr::Slot(1), Instr::Call(FNS[op - 15], 2)] }
                else { vec![Instr::Slot(0), Instr::Call(FNS[op - 15], 1)] };
            let (k, n) = match eval(&Expr::new(code), &slots, &[], &mut 0) {
                Value::Null => (0, 0), Value::Bool(b) => (1, b as u64), Value::Int(i) => (2, i as u64),
                Value::Double(d) => (3, if d.is_nan() { 0x7ff8 << 48 } else { d.to_bits() }), Value::String(s) => (4, s.bytes().fold(7, |h: u64, b| h.wrapping_mul(31).wrapping_add(b as u64))), Value::List(l) => (5, l.len() as u64), v => panic!("{v:?}"),
            };
            out.push(k); out.extend(n.to_le_bytes());
        }
        std::fs::write(std::env::var("OUT").unwrap(), out).unwrap();
    }
    #[test]
    fn speed() {
        let Ok(which) = std::env::var("SPEED") else { return };
        let rounds: usize = std::env::var("ROUNDS").unwrap().parse().unwrap();
        let slots = match &which[..1] {
            "i" => [Value::Int(7), Value::Int(3)], "d" => [Value::Double(7.5), Value::Double(1.5)], "m" => [Value::Int(7), Value::Double(1.5)],
            _ => [Value::string("alpha"), Value::string("beta")] };
        let two = |op| vec![Instr::Slot(0), Instr::Slot(1), Instr::Binary(op)];
        use BinaryOp::*;
        let codes: Vec<Vec<Instr>> = match &which[1..] {
            "arith" => vec![two(Add), two(Sub), two(Mul), two(Div), two(Mod)],
            "cmp" => vec![two(Eq), two(Ne), two(Lt), two(Le), two(Gt), two(Ge)],
            "long" => { let mut c = vec![Instr::Slot(0)]; for n in 0..40 { c.push(Instr::Slot(1)); c.push(Instr::Binary([Add, Sub, Mul, Sub, Mod][n % 5])); } vec![c] }
            "sort" => { let n = |i: i64| if which.starts_with('i') { Value::Int(i * 37 % 101) } else { Value::Double((i * 37 % 101) as f64 + 0.5) };
                vec![vec![Instr::Push(Value::list((0..100).map(n).collect())), Instr::Call(Sort, 1)]] }
            "few" => vec![vec![Instr::Slot(0), Instr::Slot(1), Instr::Call(Min, 2)], vec![Instr::Slot(0), Instr::Slot(1), Instr::Call(Max, 2)], vec![Instr::Slot(0), Instr::Slot(1), Instr::Push(Value::Int(9)), Instr::Call(Clamp, 3)]],
            "neg" => vec![vec![Instr::Slot(0), Instr::Unary(UnaryOp::Neg)]],
            "floor" => vec![vec![Instr::Slot(0), Instr::Call(Floor, 1)]],
            "abs" => vec![vec![Instr::Slot(0), Instr::Call(Abs, 1)]],
            "pow" => vec![vec![Instr::Slot(0), Instr::Slot(1), Instr::Call(Pow, 2)]],
            _ => vec![vec![Instr::Slot(0), Instr::Unary(UnaryOp::Neg)], vec![Instr::Slot(0), Instr::Call(Floor, 1)], vec![Instr::Slot(0), Instr::Call(Abs, 1)], vec![Instr::Slot(0), Instr::Slot(1), Instr::Call(Pow, 2)]],
        };
        let codes: Vec<Expr> = codes.into_iter().map(Expr::new).collect();
        let mut stack = Vec::new();
        for _ in 0..rounds { for e in &codes { std::hint::black_box(eval_in(e, std::hint::black_box(&slots), &[], &[], &mut 0, &mut stack)); } }
    }
}
