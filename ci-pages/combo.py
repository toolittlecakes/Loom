import json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, "rust/runtime-proof")
import pixels
from replay import prepare
from pages import PAGES
swift, native = [Path(a).resolve() for a in sys.argv[1:3]]

def compare(left, right, steps, scale, sizes, signature=b"LPX1", **_):
    bad, asked = [], []
    for step in range(steps):
        pair = []
        for side, stream in (("Swift", left), ("Rust", right)):
            slots, header = pixels.frame_header(stream, side, step); w, h = pixels.dimensions(header, signature, step, scale, side)
            pair.append((w, h, pixels.read(stream, w * h * 4, side, step), slots))
        if scale == 1: sizes.append(pair[0][:2])
        if pair[0][3] != pair[1][3]: asked.append(step)
        if pair[0][:3] != pair[1][:3]:
            w, h, a, _ = pair[0]; b = pair[1][2]
            if pair[0][:2] != pair[1][:2]: bad.append([step, "size", pair[0][:2], pair[1][:2]]); continue
            d = [i // 4 for i in range(0, len(a), 4) if a[i:i + 4] != b[i:i + 4]]
            top = max(abs(a[4 * p + k] - b[4 * p + k]) for p in d for k in range(4)); p = max(d, key=lambda p: max(abs(a[4 * p + k] - b[4 * p + k]) for k in range(4)))
            xs = [p % w for p in d]; ys = [p // w for p in d]
            if os.environ.get("MAPS") and step == int(os.environ["MAPS"]) and scale == 1:
                for y in range(min(ys), max(ys) + 1): print("MAP", step, y, " ".join(a[4 * (y * w + x):4 * (y * w + x) + 3].hex()[::2] + ("=" if a[4 * (y * w + x):4 * (y * w + x) + 3] == b[4 * (y * w + x):4 * (y * w + x) + 3] else ":" + b[4 * (y * w + x):4 * (y * w + x) + 3].hex()[::2]) for x in range(min(xs), max(xs) + 1, 2)), flush=True)
            bad.append([step, len(d), "max", top, "box", min(xs), min(ys), max(xs), max(ys), "at", p % w, p // w, a[4 * p:4 * p + 3].hex(), b[4 * p:4 * p + 3].hex()])
    return dict(status="different" if bad or asked else "equal", steps=bad, slots=asked, nonuniformFrames=steps)
pixels.compare = compare

def run(item):
    name, body = item; steps = None
    if isinstance(body, tuple): body, steps = body
    go = {"handle": {"name": "go", "args": []}}
    steps = steps or [go, {"advance": 60}, {"advance": 70}, {"advance": 600}, go, {"advance": 100}, go, {"advance": 90}, {"advance": 700}]
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp); source = root / "g.loom"; source.write_text(("state shown = true\non go() { shown = !shown }\n" if name.startswith("hex") else "state on = false\non go() { on = !on }\n") + body)
        source.with_suffix(".mock.json").write_text(json.dumps(dict(width=160, height=100, actions=steps)))
        bundle = root / "bundles/0"
        try:
            p = subprocess.run([swift, "prepare", source, bundle], capture_output=True, text=True)
            if p.returncode: return name, "NOT COMPILED", (p.stderr + p.stdout)[-300:]
            if name.startswith("hex"):
                for f in bundle.rglob("*"):
                    if f.is_file() and f.read_bytes()[:4] == b"LOOM": print("HEX", name, f.name, f.read_bytes().hex(), flush=True)
            row = dict(page=str(source), recorded=True, bundle=str(bundle)); folder = root / "projection/0"; folder.mkdir(parents=True)
            prepare(swift, row, folder, root / "telegram/profile")
            r = pixels.page(row, swift, native, 60, root)
            if r['status'] == 'unavailable': return name, 'unavailable', json.dumps(r)[:1500]
            return name, r["status"], " ".join(f"{s}x {json.dumps(r[s].get('steps'))[:700]} slots {r[s].get('slots')}" for s in ("1", "2") if s in r and r[s]["status"] != "equal") or json.dumps(r)[-300:] if r["status"] != "equal" else ""
        except Exception as error: return name, "FAILED", str(error)[-400:]
with ThreadPoolExecutor(4) as pool:
    done = list(pool.map(run, PAGES.items()))
for name, status, detail in done: print("COMBO", status, "|", name, "|", detail.replace("\n", " / "), flush=True)
print("COMBO total", len(done), "equal", sum(s == "equal" for _, s, _ in done), flush=True)
