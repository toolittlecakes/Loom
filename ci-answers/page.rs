use loom_runtime::{binary::DecodeProfile, document::decode, model::{ExprId, Trust}, session::Session};
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let (rounds, bytes) = (a[2].parse::<usize>().unwrap(), std::fs::read(&a[1]).unwrap());
    let mut page = Session::open(decode(&bytes, DecodeProfile::Bundled).unwrap(), Trust::App).unwrap();
    let count = page.document().program.expressions.len() as u32;
    let good: Vec<u32> = (0..count).filter(|&e| page.evaluate(ExprId(e), &[], |_, v| Ok(std::hint::black_box(v))).is_ok()).collect();
    if rounds == 0 { eprintln!("{} of {count} expressions", good.len()); }
    for _ in 0..rounds { for &e in &good { page.evaluate(ExprId(e), &[], |_, v| Ok(std::hint::black_box(v))).unwrap(); } }
}
