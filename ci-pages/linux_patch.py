import re
p = "rust/runtime-proof/swift/PixelCapture.swift"; s = open(p).read()
def sub(a, b):
    global s
    assert s.count(a) == 1, (a, s.count(a)); s = s.replace(a, b)
sub("import ImageIO\n", "")
sub("static let surfaces = NSMapTable<LoomRuntime, Screen>(keyOptions: [.weakMemory, .objectPointerPersonality], valueOptions: .weakMemory)",
    "final class Held { weak var runtime: LoomRuntime?; weak var screen: Screen?; init(_ r: LoomRuntime, _ s: Screen) { runtime = r; screen = s } }\n    static var surfaces = [ObjectIdentifier: Held]()")
sub("surfaces.setObject(screen, forKey: screen.runtime)", "surfaces[ObjectIdentifier(screen.runtime)] = Held(screen.runtime, screen)")
sub("let surface = surfaces.object(forKey: runtime), surface", "let held = surfaces[ObjectIdentifier(runtime)], held.runtime === runtime, let surface = held.screen, surface")
i = s.index("              let source = CGImageSourceCreateWithURL"); j = s.index("        else { throw LoomToolError(\"missing RGBA8 capture\") }")
s = s[:i].rstrip().rstrip(",") + ", let image = decoded(file)\n" + s[j:]
sub("        if image.bytesPerRow == image.width * 4 { return output.write(bytes.prefix(image.height * image.bytesPerRow)) }\n", "        output.write(image.bytes)\n")
i = s.index("        for row in 0..<image.height {"); j = s.index("        }\n", s.index("output.write(bytes[start")) + len("        }\n")
s = s[:i] + s[j:]
sub("    static func write(_ step: Int,", '''    static func decoded(_ file: URL) -> (width: Int, height: Int, bytes: Data)? {
        let task = Process(), pipe = Pipe()
        task.executableURL = URL(fileURLWithPath: "/usr/bin/convert")
        task.arguments = [file.path, "-depth", "8", "rgba:-"]
        task.standardOutput = pipe
        guard let head = try? Data(contentsOf: file).prefix(24), head.count == 24, (try? task.run()) != nil else { return nil }
        let bytes = pipe.fileHandleForReading.readDataToEndOfFile()
        task.waitUntilExit()
        let number = { (at: Int) in head[at..<at + 4].reduce(0) { $0 << 8 | Int($1) } }
        let (width, height) = (number(16), number(20))
        return bytes.count == width * height * 4 ? (width, height, bytes) : nil
    }
    static func write(_ step: Int,''')
open(p, "w").write(s)
p = "rust/render/desktop_page.rs"; s = open(p).read()
sub("                        Err(error) => return Err(error),\n                    }\n                    Ok(())\n                });",
    "                        Err(error) => { eprintln!(\"TEXTROW {:?} {:?}\", error, about); return Err(error) }\n                    }\n                    Ok(())\n                });")
sub("                    let blocks_before = self.blocks.len();\n                    let mut used_inline = false;",
    "                    let blocks_before = self.blocks.len();\n                    let about = format!(\"element {} text {:?} spans {:?} properties {:?}\", layer.element, request.text, request.spans, request.properties.iter().map(|p| p.key).collect::<Vec<_>>());\n                    let mut used_inline = false;")
open(p, "w").write(s)
p = "rust/runtime-proof/pixels.py"; s = open(p).read()
sub('"unrecorded host call ", "UnboundFunction("', '"unrecorded host call ", "UnboundFunction(", "standard library function"')
open(p, "w").write(s)
