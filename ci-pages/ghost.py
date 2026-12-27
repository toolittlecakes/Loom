import json, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, "rust/runtime-proof")
import pixels
from replay import prepare
swift, native = [Path(a).resolve() for a in sys.argv[1:3]]
NAME = ""
def runs(d, w, h, x):
    out = []
    for y in range(h):
        c = "%02x%02x%02x" % tuple(d[4 * (y * w + x)] if False else d[4 * (y * w + x) + k] for k in range(3))
        if not out or out[-1][1] != c: out.append((y, c))
    return " ".join(f"{y}:{c}" for y, c in out)
def compare(left, right, steps, scale, sizes, signature=b"LPX1"):
    bad = []
    for step in range(steps):
        pair = []
        for side, stream in (("Swift", left), ("Rust", right)):
            _, header = pixels.frame_header(stream, side, step); w, h = pixels.dimensions(header, signature, step, scale, side)
            pair.append((w, h, pixels.read(stream, w * h * 4, side, step)))
        if scale == 1: sizes.append(pair[0][:2])
        if pair[0] != pair[1]: bad.append(step)
        if scale == 1 and step < 12:
            w, h = pair[0][:2]
            print("GHOST", NAME, step, "same" if pair[0] == pair[1] else "DIFFERS", "swift", runs(pair[0][2], w, h, w // 2), "" if pair[0] == pair[1] else "rust " + runs(pair[1][2], w, h, w // 2), flush=True)
    return dict(status="different" if bad else "equal", steps=bad or steps, nonuniformFrames=steps)
pixels.compare = compare
old = 'Rect().fill("#cc6633").frame(width: 60, height: 40).transition("|fade/0.2")'
def page(back, body, extra=""):
    return f'''state visible = true
on hide() {{ visible = !visible }}
ScrollView {{ List(spacing: 0) {{
    for i in range(50) key i {{
        if i == 0 {{ HStack {{ {body} }}.frame(width: 160, height: 44){back}.sticky() }} else {{ Rect().fill(i % 2 == 0 ? "#33cc66" : "#242424").frame(width: 160, height: 20) }}
    }}
}} }}.frame(width: 160, height: 80)
'''
blue = '.background("#003399")'; gone = f"if visible {{ {old} }}"
rest = [{"advance": 300}]; far = [{"scroll": 50}, {"advance": 300}]
C = {
  "rest": (page(blue, gone), rest), "pinned": (page(blue, gone), far), "pinned no background": (page("", gone), far),
  "pinned with mark": (page(blue, 'Rect().fill("#ffffff").frame(width: 10, height: 10)\n' + gone), far),
  "pinned comes": (page(blue, gone.replace("if visible", "if !visible")), far),
  "row by its last point": (page(blue, gone), [{"scroll": 43}, {"advance": 300}]),
  "row just gone": (page(blue, gone), [{"scroll": 44}, {"advance": 300}]),
  "own fade": (page(blue, gone.replace("|fade/0.2", "fade").replace(".transition", ".animation(duration: 0.2, curve: \"linear\").transition")), far),
  "list gets shorter": (page(blue, gone).replace("range(50)", "range(visible ? 50 : 3)"), far),
  "header row removed": (page(blue, old).replace("range(50)", "range(visible ? 50 : 49)").replace("key i {", "key (visible ? i : i + 1) {").replace("if i == 0", "if i == 0 && visible").replace(".sticky()", '.sticky().transition("|fade/0.2")'), far),
  "header row removed in sight": (page(blue, old).replace("range(50)", "range(visible ? 50 : 49)").replace("key i {", "key (visible ? i : i + 1) {").replace("if i == 0", "if i == 0 && visible").replace(".sticky()", '.sticky().transition("|fade/0.2")'), [{"scroll": 20}, {"advance": 300}]),
  "row 3 removed": ("state visible = true\non hide() { visible = !visible }\nScrollView { List(spacing: 0) {\n for i in range(visible ? 50 : 49) key (visible || i < 3 ? i : i + 1) {\n if visible && i == 3 { Rect().fill(\"#cc6633\").frame(width: 160, height: 20).transition(\"|fade/0.2\") } else { Rect().fill(\"#33cc66\").frame(width: 160, height: 20) }\n }\n} }.frame(width: 160, height: 70)\n", rest),
  "row 4 removed": ("state visible = true\non hide() { visible = !visible }\nScrollView { List(spacing: 0) {\n for i in range(visible ? 50 : 49) key (visible || i < 4 ? i : i + 1) {\n if visible && i == 4 { Rect().fill(\"#cc6633\").frame(width: 160, height: 20).transition(\"|fade/0.2\") } else { Rect().fill(\"#33cc66\").frame(width: 160, height: 20) }\n }\n} }.frame(width: 160, height: 70)\n", rest),
  "scroll in the fade": (page(blue, gone), far + ["scroll"]),
}
for NAME, (body, first) in C.items():
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp); source = root / "g.loom"; source.write_text(body)
        hide = {"handle": {"name": "hide", "args": []}}; moves = "scroll" in first; first = [a for a in first if a != "scroll"]
        steps = [*first, hide, {"advance": 50}, *([{"scroll": 90}] if moves else []), {"advance": 60}, {"advance": 200}]
        source.with_suffix(".mock.json").write_text(json.dumps(dict(width=160, height=80, actions=steps)))
        bundle = root / "bundles/0"
        try:
            subprocess.run([swift, "prepare", source, bundle], check=True)
            row = dict(page=str(source), recorded=True, bundle=str(bundle)); folder = root / "projection/0"; folder.mkdir(parents=True)
            prepare(swift, row, folder, root / "telegram/profile")
            r = pixels.page(row, swift, native, 60, root); print("CHECK ghost", NAME, r["status"], json.dumps(r.get("1"))[:200], flush=True)
        except Exception as error: print("CHECK ghost", NAME, "FAILED", str(error)[:400], flush=True)
