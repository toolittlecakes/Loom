import Foundation
import LoomCompiler
import LoomCore
@main struct Bench { static func main() throws {
    let ink = try LoomShaderLanguage.compile("LOOM_INSTANCE(dot) { float d = length(instance.uv - 0.5); return half4(instance.args) * half(saturate(1 - d * 2) * instance.opacity); }", name: "dot")
    let place = try LoomShaderLanguage.compile("LOOM_PLACE(spot) { float i = instance.index; return float4x4(float4(20 + i * 4, 30 + i * 2, 24, i * 0.3), float4(0.5, 0.2, 0.1, 0.5), float4(0), float4(0.8, 0, 0, 0)); }", name: "spot")
    let texture = InstanceTexture(width: 64, height: 64, bgra: (0 ..< 64 * 64 * 4).map { UInt8($0 * 73 % 256) })!
    var packed: [Float] = []
    for i in 0 ..< 200 { let n = Float(i); packed += [10 + n * 1.3, 12 + n, 14 + n.truncatingRemainder(dividingBy: 9), i % 7 == 0 ? -18 : 18, 1, i % 2 == 0 ? 0 : n * 0.1, 0.7, 0, 0.1, 0.1, 0.5, 0.5, 0.4, 0.3, 0.2, 0.6, 0, 0, 0, 0] }
    func hash(_ c: [SIMD4<Float>]) -> UInt64 { c.reduce(14695981039346656037) { h, v in (0 ..< 4).reduce(h) { ($0 ^ UInt64(v[$1].bitPattern)) &* 1099511628211 } } }
    func time(_ name: String, _ run: () throws -> UInt64) rethrows {
        guard CommandLine.arguments.count < 2 || name.hasPrefix(CommandLine.arguments[1]) else { return }
        var best = Double.infinity, h: UInt64 = 0
        for _ in 0 ..< 25 { let t = clock(); h = try run(); best = min(best, Double(clock() - t) / 1000) }
        print(name, String(format: "%.2f ms", best), String(h, radix: 16))
    }
    func raster(_ shader: Bool) throws -> UInt64 {
        let r = InstanceRaster(width: 600, height: 500, size: CGSize(width: 300, height: 250), fragment: shader ? try LoomShaderMachine(ink) : nil, texture: shader ? nil : texture, arguments: [], time: 0)
        for i in 0 ..< 200 { r.draw(Quad(packed, at: i)!) }
        return hash(r.color)
    }
    try time("atlas ") { try raster(false) }
    try time("shader") { try raster(true) }
    try time("placed") {
        let f = try LoomShaderMachine(ink), p = try LoomShaderMachine(place)
        var c = [SIMD4<Float>](repeating: .zero, count: 300_000)
        LoomPlacedSprites.draw(fragment: f, placer: p, count: 60, size: SIMD2(300, 250), width: 600, height: 500, time: 0, arguments: [], into: &c)
        return hash(c)
    }
} }
