
#[cfg(test)]
mod ci_answers {
    use crate::{binary::Constants, model::Value, values::Arena};
    const TEXTS: [&str; 8] = ["", "2", "-3", "2.5", "9007199254740993", "nan", "inf", "x"];
    fn read(b: &[u8], arena: &mut Arena) -> Value {
        let n = u64::from_le_bytes(b[1..].try_into().unwrap());
        match b[0] { 0 => Value::Null, 1 => Value::Bool(n != 0), 2 => Value::Int(n as i64), 4 => arena.string(TEXTS[n as usize].into()).unwrap(),
            5 => arena.list(&[Value::Int(1)]).unwrap(), _ => Value::Double(f64::from_bits(n)) }
    }
    #[test]
    fn answers() {
        let Ok(path) = std::env::var("CASES") else { return };
        let (constants, mut arena, mut out) = (Constants::default(), Arena::default(), Vec::new());
        for c in std::fs::read(path).unwrap().chunks_exact(19) {
            let (a, b) = (read(&c[1..10], &mut arena), read(&c[10..], &mut arena));
            let v = match c[0] {
                op @ 0..14 => crate::operations::binary(&constants, &mut arena, op, a, b),
                14 => NEGATION,
                op => { let code = [6, 7, 8, 9, 34, 35, 36, 37, 38, 39][op as usize - 15];
                    let args = [a, b]; super::call(&constants, &mut arena, code, &args[..if code == 37 || code == 38 { 2 } else { 1 }]) }
            };
            let (k, n) = match v.unwrap() {
                Value::Null => (0, 0), Value::Bool(b) => (1, b as u64), Value::Int(i) => (2, i as u64),
                Value::Double(d) => (3, if d.is_nan() { 0x7ff8 << 48 } else { d.to_bits() }), Value::String(s) => (4, crate::values::Values { constants: &constants, arena: &arena }.string(s).unwrap().bytes().fold(7, |h: u64, b| h.wrapping_mul(31).wrapping_add(b as u64))), Value::List(l) => (5, crate::values::Values { constants: &constants, arena: &arena }.list(l).unwrap().len() as u64), v => panic!("{v:?}"),
            };
            out.push(k); out.extend(n.to_le_bytes());
        }
        std::fs::write(std::env::var("OUT").unwrap(), out).unwrap();
    }
}
