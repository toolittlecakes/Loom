import Foundation
func text(_ bytes: ArraySlice<UInt8>) -> String? {
    var bits: UInt8 = 0
    for byte in bytes { bits |= byte }
    let text = String(decoding: bytes, as: UTF8.self)
    if bits < 0x80 { return text }
    return text.utf8.elementsEqual(bytes) ? text : nil
}
let bom = Array("\u{FEFF}bom".utf8)
print("MARK old \(String(bytes: bom[...], encoding: .utf8)!.utf8.count) new \(text(bom[...])!.utf8.count) of \(bom.count); invalid old \(String(bytes: [255, 65][...], encoding: .utf8) == nil) new \(text([255, 65][...]) == nil)")
for (name, s) in [("12 ascii", "message.text"), ("40 cyrillic", "Привет, как дела? Увидимся завтра в семь"), ("2000 mixed", String(repeating: "Hello, привет 👋 ", count: 100))] {
    let pad = [UInt8](repeating: 1, count: 7) + Array(s.utf8) + [2], range = 7 ..< pad.count - 1, n = max(2000, 4_000_000 / range.count)
    func run(_ f: () -> Int) -> Double {
        var best = Double.infinity
        for _ in 0 ..< 9 { let t = DispatchTime.now().uptimeNanoseconds; var k = 0; for _ in 0 ..< n { k &+= f() }; if k == 0 { print("") }; best = min(best, Double(DispatchTime.now().uptimeNanoseconds - t) / Double(n)) }
        return best
    }
    print("MARK \(name): old \(Int(run { String(bytes: pad[range], encoding: .utf8)!.utf8.count })) ns, new \(Int(run { text(pad[range])!.utf8.count })) ns")
}
