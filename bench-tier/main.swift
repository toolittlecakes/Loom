import Foundation
@testable import LoomCompiler
@testable import LoomCore

let expressions = [
    "(phase + i) % 3 == 0 ? 1 : 0.4",
    "\"\\(tick + i) s\"",
    "\"\\(it.name) — \\(it.status) \\(n + it.id * 2)\"",
    "it.online ? (it.id > 3 ? \"a\" : \"b\") : \"\\(it.name)!\"",
    "!(it.online) ? -it.id : -(n * 2.5)",
    "contains(lower(s), upper(t))",
    "contains(rec, it.name)",
    "contains(list, phase)",
    "s + \" \" + t",
    "it.tags.count > 1 ? it.tags.first : it.missing ?? \"none\"",
    "rec.inner.value * 2 + (flag ? 1 : 0)",
    "t.count == 0 ? \"empty\" : t",
    "n / 0 == 0 ? n % 0 : -n",
    "flag && it.online || !flag ? \"\\(phase)\\(tick)\\(s)\\(t)\" : \"x\"",
    "list.count > 2 ? list.last : list.first",
    "upper(it.name ?? \"x\")",
    "count(list) > 2 ? lower(\"\\(s)A\") : str(n)",
    "\"\\(count(items)) of \\(max(n, phase)) \\(fixed(n, 2))\"",
    "l10n(\"Key.\\(phase)\")",
    "join(list, \", \") + \" / \" + padStart(str(tick), 4, \"0\")",
    "(tick * 9223372036854775807 + 1) % (phase - 2) == 0 ? -flag : !n",
    "it.id * 2.5 - (flag ? tick : n) / 3 >= 1 ? it.id % 0 : (t ?? 4) * 2",
    "(flag + 1) * (phase > 2 ? 1.5 : 2) - -tick",
    "rec.inner.value + it.id * (phase % 2 == 0 ? 1 : -1) + (it.missing ?? 0)",
    "\"\\(phase * 3 % 4)/\\(it.id + n) \\(!flag)\"",
    "rec.inner == it.id ? s.count : rec.missing ?? t.count",
    "s.count > 40 && rec.inner != nil ? -s.count : list.count * 2",
    "rec.num + it.id * (rec.flag ? 1 : -1) + (rec.missing ?? 0)",
    "max(0, 1 - n / 3) * (phase + cos(n * 0.5) * 20) - sin(tick)",
    "clamp(n / 4, 0, 1) + clamp(tick, 3, 9) * clamp(n, 5, 2)",
    "floor(n * 1.5) % 3 + ceil(n / 2) - round(n * 0.7) + abs(-n)",
    "sqrt(n - 1) + pow(n, 2) + pow(n / 2, 0.5) + atan2(n, phase - 2) + tan(n)",
    "min(t, n) == n ? max(rec.missing, n) : min(n, rec.missing) + 1",
    "max(flag, n) * 2 + min(it.id, 2.0) + abs(rec.missing)",
    "floor(it.name) == nil ? clamp(t, 1, 3) : max(s, 1)",
    "max(list, 3) == 3 || min(flag, list) == nil",
    "flag ? cos(n) : it.online ? sin(n) : it.tags.count + floor(t)",
    "flag && n > 2",
    "n > 9 || flag",
    "(rec.missing ?? n) * 2",
    "rec.flag && n > 2 || tick < 0 ? n * 2 : 1",
    "s.count",
    "t.count + 1",
    "it.tags.count",
    "it.missing ?? tick",
]

let numbers: [Value] = [.null, .bool(true), .bool(false), .int(0), .int(1), .int(-1), .int(3), .int(-7), .int(.min), .int(.max), .int(9007199254740993), .double(0), .double(-0.0), .double(1), .double(0.5), .double(-1.5), .double(3), .double(2.5), .double(9007199254740992), .double(9223372036854775808), .double(-9223372036854775808), .double(1e300), .double(.nan), .double(.infinity), .double(-.infinity), .double(5e-324)]
let others: [Value] = [.string(""), .string("2"), .string("-3"), .string("2.5"), .string("9007199254740993"), .string("nan"), .string("inf"), .string("x"), .string("X"), .list([]), .list([.int(1)]), .list([.double(1)]), .record(["a": .int(1)]), .record([:])]
let ops = (0..<14).map { BinaryOp(rawValue: UInt8($0))! }
if CommandLine.arguments[1] == "dump" {
    let all = numbers + others
    func show(_ name: String, _ code: [Instr], _ arguments: [Value]) {
        let expr = Expr(code: code), program = [expr]
        var out = ["\(VM.eval(expr, slots: arguments, locals: [], env: nil, program: program))"]
        var a = 0, b = 0, c = 0
        out.append("\(VM.interpret(expr, arguments, [], nil, program, 0, &a, VMStack.current)) \(a)")
        out.append(FastTree.build(code).map { "\($0.eval(arguments, [], nil, &b)) \(b)" } ?? "-")
        for speculate in [true, false] {
            c = 0
            out.append(Kernel.build(0, program, speculate: speculate).map { k in k.run(arguments, ValueBuffer([]), nil, program, &c).map { "\($0) \(c)" } ?? "miss" } ?? "-")
        }
        print(name, arguments, out)
    }
    for op in ops { for x in all { for y in all {
        show("\(op)", [.slot(0), .slot(1), .binary(op)], [x, y])
        show("const \(op)", [.push(x), .push(y), .binary(op)], [])
    } } }
    for op in [UnaryOp.not, .neg] { for x in all { show("\(op)", [.slot(0), .unary(op)], [x]); show("const \(op)", [.push(x), .unary(op)], []) } }
    for fn in [Builtin.abs, .round, .floor, .ceil, .sin, .cos, .tan, .sqrt] { for x in all { show("\(fn)", [.slot(0), .call(fn, 1)], [x]) } }
    for fn in [Builtin.min, .max, .atan2, .pow] { for x in all { for y in all { show("\(fn)", [.slot(0), .slot(1), .call(fn, 2)], [x, y]) } } }
    for x in all { for y in all { print("order", x, y, VM.sortOrder(x, y), VM.equal(x, y)) } }
    exit(0)
}
if CommandLine.arguments[1] == "op" {
    let kinds: [(String, Value, Value)] = [("ii", .int(7), .int(3)), ("dd", .double(7.5), .double(3)), ("id", .int(7), .double(3.5)), ("ss", .string("alpha"), .string("beta")), ("nn", .null, .int(3)), ("bb", .bool(true), .bool(false))]
    let (name, a, b) = kinds[Int(CommandLine.arguments[2])! / 14], op = ops[Int(CommandLine.arguments[2])! % 14], rounds = Int(CommandLine.arguments[3])!
    let expr = Expr(code: [.slot(0), .slot(1), .binary(op)]).fusing(), slots = [a, b], program = [expr]
    var sink = 0
    for _ in 0..<rounds { var steps = 0; if VM.eval(expr, slots: slots, locals: [], env: nil, program: program, work: &steps).isTruthy { sink += steps } }
    print(name, op, sink); exit(0)
}

let tier = CommandLine.arguments[1], wanted = Int(CommandLine.arguments[2])!, rounds = Int(CommandLine.arguments[3])!
func compiled(_ text: String) throws -> Document {
return try LoomCompiler.compile("""
state phase = 0
state tick = 0
state n = 1
state s = ""
state t = ""
state flag = false
state rec = ["inner": ["value": 1], "num": 0, "flag": false]
state list = []
state items = []
VStack { for it, i in items { Text(\(text)) } }
""")
}
let doc = try compiled(expressions[wanted]), plain = Set(try compiled("\"\"").exprs.map { "\($0.code)" })
let found = doc.exprs.indices.filter { !plain.contains("\(doc.exprs[$0].code)") }
guard found.count == 1, let index = found.first, case .none = doc.exprs[index].fast, FastTree.build(doc.exprs[index].code) != nil else { print("SKIP", found.count); exit(0) }
let ex = doc.exprs[index], fused = doc.exprs.map { $0.fusing() }
let given: [String: Value] = ["phase": .int(2), "tick": .int(11), "n": .double(2.5), "s": .string("abab"), "t": .string("t2"), "flag": .bool(true), "rec": .record(["inner": .record(["value": .int(2)]), "num": .int(6), "flag": .bool(true)]), "list": .list([.int(0), .int(1), .int(2)])]
let slots = doc.state.map { given[$0.name] ?? $0.initial }
let locals: [Value] = [.record(["id": .int(2), "name": .string("Name 2"), "status": .string("online"), "online": .bool(true), "tags": .list([.string("t2"), .int(2)])]), .int(2)]
let env = DefaultEnvironment(strings: ["Key.2": "two"]), buffer = ValueBuffer(locals)
let tree = FastTree.build(ex.code)!, kernel = Kernel.build(index, doc.exprs)
var sink = 0
let from = DispatchTime.now().uptimeNanoseconds
switch tier {
case "tree": for _ in 0..<rounds { var steps = 0; if tree.eval(slots, buffer, env, &steps).isTruthy { sink += steps } }
case "build": for _ in 0..<rounds { if FastTree.build(ex.code) != nil { sink += 1 } }
case "vm": for _ in 0..<rounds { var steps = 0; if VM.eval(fused[index], slots: slots, locals: buffer, env: env, program: fused, work: &steps).isTruthy { sink += steps } }
default:
    guard let kernel else { print("NOKERNEL"); exit(0) }
    for _ in 0..<rounds { var steps = 0; guard let v = kernel.run(slots, buffer, env, fused, &steps) else { print("MISS"); exit(0) }; if v.isTruthy { sink += steps } }
}
print("ns", Double(DispatchTime.now().uptimeNanoseconds - from) / Double(max(1, rounds)), "sink", sink, "code", ex.code.count)
