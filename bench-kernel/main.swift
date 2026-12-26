import Foundation
import LoomCompiler
import LoomCore

let source = """
state ents = map(range(400), i => ["x": i * 1.5, "y": i, "vx": i % 3 - 1])
state out = []
state deep = map(range(400), i => ["x": i, "n": [i]])
on map(dt) { out = map(ents, e => ["x": e.x + dt, "y": e.y]) }
on mapnested(dt) { out = map(ents, e => ["x": e.x + dt, "n": [e.y, dt]]) }
on place(dt) { ents = map(ents, e => ["x": e.x + dt, "y": e.y, "vx": e.vx]) }
on store(dt) { for i in range(count(ents)) { let e = ents[i]; ents[i] = ["x": e.x + dt, "y": e.y, "vx": e.vx] } }
on placenested(dt) { deep = map(deep, e => ["x": e.x + dt, "n": [e.x, dt]]) }
on storenested(dt) { for i in range(count(deep)) { deep[i] = ["x": i + dt, "n": [i, dt]] } }
on locals(dt) { var a = 0; var b = 1; for e in ents { a += e.x * dt; b = a - b }; out = [a, b] }
on short(dt) { var a = 0; for i in range(2) { a += i * dt }; out = a }
state floats = map(range(400), i => (i * 37 % 400) + 0.5)
state ids = map(range(400), i => i)
on findeq(dt) { out = find(ents, e => e.y == 399) }
on filterlt(dt) { out = filter(ents, e => e.y < 200) }
on filterdbl(dt) { out = filter(ents, e => e.x > 200.5 && e.y != 7) }
on filterbool(dt) { out = count(filter(ents, e => e.vx == 1 || e.x <= dt)) }
on sortdbl(dt) { out = sortBy(floats, f => f * -1.0) }
on hasdbl(dt) { out = contains(floats, 1000.5 + dt) }
on hasint(dt) { out = contains(ids, 1000) }
on hasnone(dt) { out = contains(floats, 1000) }
on negmod(dt) { var a = 0; for e in ents { a += -(e.x % 2.5) + abs(e.vx) + floor(e.x) }; out = a }
VStack { Text("bench") }
"""
let name = CommandLine.arguments[1], rounds = Int(CommandLine.arguments[2])!
let rt = LoomRuntime(document: try LoomCompiler.compile(source), trust: .app)
_ = rt.flush()
for n in 0..<40 { rt.handle(name, [.double(Double(n % 7))]); _ = rt.flush() }
let from = DispatchTime.now().uptimeNanoseconds
for n in 0..<rounds { rt.handle(name, [.double(Double(n % 7) + 0.5)]); _ = rt.flush() }
print(name, Double(DispatchTime.now().uptimeNanoseconds - from) / 1000 / Double(max(1, rounds)))
