import Foundation
func hex(_ s: String) -> String { s.unicodeScalars.map { String($0.value, radix: 16) }.joined(separator: ".") }
var out = ""
for code in Array(UInt32(0x80)..<0x20000) + Array(UInt32(0xE0000)..<0xE0200) {
    guard let c = Unicode.Scalar(code) else { continue }
    let s = String(Character(c))
    let forms = [s, s + "bc", "a" + s + "bc", "a " + s + "b", "B" + s, "a" + s + "\u{301}b", "a1" + s + "b"].map { $0.capitalized }
    let same = [s, s.isEmpty ? "" : s + "Bc", "A" + s + "bc", "A " + s + "b", "B" + s, "A" + s + "\u{301}b", "A1" + s + "b"]
    if forms.map(hex) != same.map(hex) { out += String(code, radix: 16) + " " + forms.map(hex).joined(separator: " ") + "\n" }
}
try! out.write(toFile: "all.out", atomically: true, encoding: .utf8)
var pairs = ""
let L = ["a", "B", "é", "п", "П", "ß", "ǆ", "ŉ", "ﬁ", "ა", "ᾳ", "ı", "İ", "Σ", "σ", "ς", "1", "_", "-", "'", "’", "ʼ", ".", ",", ":", ";", "!", "\"", "/", "@", "^", "`", "&", "·", "\u{ad}", "\u{200d}", "\u{301}", " ", "\n", "\u{a0}", "日", "ア", "ع", "ª", "ʰ", "ⅷ", "ⓐ", "👍", "\u{345}", "ǆ", "\\", "+", "$", "%", "(", "\u{2019}", "\u{200b}", "\u{2d}", "\u{387}", "\u{5f3}", "\u{b7}", "ﬃ", "ΐ", "i\u{307}"]
for a in L { for b in L { for c in L { let s = a + b + c; pairs += hex(s) + " " + hex(s.capitalized) + "\n" } } }
try! pairs.write(toFile: "triples.out", atomically: true, encoding: .utf8)
