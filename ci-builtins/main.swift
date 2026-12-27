import Foundation
import LoomCore

struct Input {
    let b: [UInt8]; var at = 0
    mutating func n(_ c: Int) -> UInt64 { defer { at += c }; return (0..<c).reversed().reduce(UInt64(0)) { $0 << 8 | UInt64(b[at + $1]) } }
    mutating func s() -> String { let c = Int(n(4)); defer { at += c }; return String(decoding: b[at..<at + c], as: UTF8.self) }
    mutating func v() -> Value {
        switch n(1) {
        case 0: return .null
        case 1: return .bool(n(1) != 0)
        case 2: return .int(Int(Int64(bitPattern: n(8))))
        case 3: return .double(Double(bitPattern: n(8)))
        case 4: return .string(s())
        case 5: let c = Int(n(4)); return .list((0..<c).map { _ in v() })
        default: let c = Int(n(4)); var d: [String: Value] = [:]; for _ in 0..<c { let k = s(); d[k] = v() }; return .record(d)
        }
    }
}
func hex(_ s: String) -> String { s.utf8.map { String(format: "%02x", $0) }.joined() }
func show(_ v: Value) -> String {
    switch v {
    case .null: return "N"
    case let .bool(b): return b ? "B1" : "B0"
    case let .int(i): return "I\(i)"
    case let .double(d): return "D" + (d.isNaN ? "nan" : String(d.bitPattern, radix: 16))
    case let .string(s): return "S" + hex(s)
    case let .list(l): return "L[" + l.map(show).joined(separator: ",") + "]"
    case let .record(r): return "R{" + r.map { hex($0.key) + ":" + show($0.value) }.sorted().joined(separator: ",") + "}"
    case let .spans(s): return "P" + hex(s.string)
    }
}
@main struct Main {
    static func main() throws {
        let at = UInt8(CommandLine.arguments[1])!
        let op: Any = at < 113 ? Builtin(rawValue: at)! as Any : EachOp(rawValue: at - 113)! as Any
        let each = at >= 113
        var input = Input(b: [UInt8](try Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[2]))))
        let codes = (UInt8(0)...(each ? 1 : 4)).map { n in Expr(code: (0..<Int32(n)).map { Instr.slot($0) } + (each ? (n == 1 ? [Instr.each(op as! EachOp, 0, 0)] : [Instr.push(.null)]) : [Instr.call(op as! Builtin, n)])) }
        let program = [Expr(code: [Instr.local(op as? EachOp == .reduce ? 1 : 0)])]
        let out = FileHandle(forWritingAtPath: CommandLine.arguments[3])!
        var text = "\(op)\n"
        while input.at < input.b.count {
            let n = Int(input.n(1)); let slots = (0..<n).map { _ in input.v() }
            text += show(VM.eval(codes[n], slots: slots, locals: [], env: nil, program: program)) + "\n"
        }
        out.write(Data(text.utf8))
    }
}
