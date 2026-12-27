import json, os, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, "rust/runtime-proof")
import pixels
from pixels import page
def compare(left, right, steps, scale, sizes, signature=b"LPX1"):
    bad = []
    for step in range(steps):
        pair = []
        for side, stream in (("Swift", left), ("Rust", right)):
            _, header = pixels.frame_header(stream, side, step); w, h = pixels.dimensions(header, signature, step, scale, side)
            pair.append((w, h, pixels.read(stream, w * h * 4, side, step)))
        if scale == 1: sizes.append(pair[0][:2])
        (w, h, a), (_, _, b) = pair
        d = [i for i in range(w * h) if a[4*i:4*i+4] != b[4*i:4*i+4]]
        if d: bad.append([step, len(d), min(i % w for i in d), d[0] // w, max(i % w for i in d), d[-1] // w, list(a[4*d[0]:4*d[0]+3]), list(b[4*d[0]:4*d[0]+3])])
    return dict(status="different" if bad else "equal", steps=bad or steps, nonuniformFrames=steps)
pixels.compare = compare
from replay import prepare
swift, native = [Path(a).resolve() for a in sys.argv[1:3]]
mark = lambda w, h, corner: f'Rect().fill("#e4e6e9").frame(width: {w}, height: {h}).cornerRadius({corner}).matchedGeometry("mark").animation(duration: 0.2, curve: "easeOut")'
def text(old, new, x):
    return f'''state on = false
on flip() {{ on = !on }}
HStack(spacing: {x}) {{
    ZStack {{ if !on {{ {old} }} }}.frame(width: 40, height: 40)
    ZStack {{ if on {{ {new} }} }}.frame(width: 40, height: 40)
}}.frame(width: 120, height: 60).background("#ffffff")
'''
same = lambda old, new: f'''state on = false
on flip() {{ on = !on }}
ZStack {{
    if !on {{ {old} }} else {{ {new} }}
}}.frame(width: 120, height: 60).background("#ffffff")
'''
C = {
 "same circle, same place": same(mark(36, 36, 999), mark(36, 36, 999)),
 "other corners, same place": same(mark(36, 36, 10), mark(36, 36, 999)),
 "same box to box, same place": same(mark(36, 36, 0), mark(36, 36, 0)),
 "circle moves": text(mark(36, 36, 999), mark(36, 36, 999), 10),
 "box moves": text(mark(36, 36, 0), mark(36, 36, 0), 10),
 "circle grows": same(mark(20, 20, 999), mark(36, 36, 999)),
 "from nothing": same(mark(0, 36, 999), mark(36, 36, 999)),
 "continuous to circle": same(mark(36, 36, '10, curve: "continuous"'), mark(36, 36, 999)),
}
for name, body in C.items():
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp); source = root / "m.loom"; source.write_text(body)
        flip = {"handle": {"name": "flip", "args": []}}
        steps = [{"advance": 300}, flip, *[{"advance": t} for t in (50, 50, 80, 40, 200)], flip, {"advance": 60}, {"advance": 300}]
        source.with_suffix(".mock.json").write_text(json.dumps(dict(width=120, height=60, actions=steps)))
        bundle = root / "bundles/0"
        try:
            subprocess.run([swift, "prepare", source, bundle], check=True)
            row = dict(page=str(source), recorded=True, bundle=str(bundle)); folder = root / "projection/0"; folder.mkdir(parents=True)
            prepare(swift, row, folder, root / "telegram/profile")
            r = page(row, swift, native, 60, root)
            print("CHECK matched", name, r["status"], json.dumps(r.get("1"))[:900], json.dumps(r.get("2"))[:900], flush=True)
        except Exception as error: print("CHECK matched", name, "FAILED", str(error)[:300], flush=True)
