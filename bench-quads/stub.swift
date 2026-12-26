struct BoundInput { func sample(_ uv: SIMD2<Float>, level: Float) -> SIMD4<Float> { .zero } }
struct LoomShaderInstanceGrid { init?(columns: Int, rows: Int) {} }
enum LoomShaderTextureSpec { static func valid(_ w: Int, _ h: Int) -> Bool { true } }
