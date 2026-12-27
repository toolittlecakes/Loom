import json, os, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, "rust/runtime-proof")
import pixels
from replay import prepare
swift, native = [Path(a).resolve() for a in (sys.argv[1], sys.argv[3])]
NAME = ""
SEEN = set()
def compare(left, right, steps, scale, sizes, signature=b"LPX1"):
    bad = []
    for step in range(steps):
        pair = []
        for side, stream in (("Swift", left), ("Rust", right)):
            _, header = pixels.frame_header(stream, side, step)
            w, h = pixels.dimensions(header, signature, step, scale, side)
            pair.append((w, h, pixels.read(stream, w * h * 4, side, step)))
        if scale == 1: sizes.append(pair[0][:2])
        if pair[0] != pair[1]: bad.append(step)
        if scale == 1:
            for side, (w, h, d) in zip(("swift", "rust "), pair):
                runs = []
                for x in range(w):
                    if not runs or runs[-1][1] != d[4 * (18 * w + x)]: runs.append([x, d[4 * (18 * w + x)]])
                marks = [x for x in range(1, w) if d[4 * (3 * w + x)] == 51 and d[4 * (3 * w + x - 1)] != 51]
                print("STRIP", NAME, step, side, "same" if pair[0] == pair[1] else "DIFFERS", "line", runs[:12], "marks", marks[:3], len(marks), flush=True)
    return dict(status="different" if bad else "equal", steps=bad or steps, nonuniformFrames=steps)
pixels.compare = compare
MARK = 'Rect().fill("#000000").frame(width: 36, height: 36).opacity(active ? 1 : 0).animation(duration: 0.2, curve: "easeOut")'
def page(count, box, tail, key="row", scroll="ScrollView(.horizontal)", first="", handler="emit(\"moved\", from, to)", start='""', item="row", own=""):
    rows = json.dumps([f"r{i}" for i in range(count)])
    return f'''state selected = {start}
state rows = {rows}
state calls = 0
component StripCell(name, active) {{
    ZStack(alignment: .topLeading) {{
        {MARK}
        Rect().fill("#33cc66").frame(width: 6, height: 6)
    }}.frame(width: 36, height: 36).id(name)
}}
on pick(id) {{ selected = id }}
on moved(from, to) {{ calls += 1 }}
{scroll} {{
    {first}
    {box} {{
        for row in rows key {key} {{ {own} StripCell(name: {item}, active: selected == {item}) }}.onMove(hold: true) {{ {handler} }}{tail}
    }}.frame(height: 36)
}}.frame(width: 360, height: 36).background("#ffffff")
'''
LIST = "List(.horizontal, spacing: 0)"
REVEAL = 'ScrollView(.horizontal, reveal: "tab." + selected, justify: .center, wheel: "horizontal")'
PLAIN = REVEAL.replace(', justify: .center, wheel: "horizontal"', "")
ROWS = ".rowHeight(36)"
def tabs(count, box, tail, **more): return page(count, box, tail, own="", **more).replace(".id(name)", '.id("tab." + name)')
SMOOTH = LIST
CASES = {
    "far": (tabs(40, LIST, ROWS, scroll=REVEAL), "r39"),
    "far-row": (tabs(40, "HStack(spacing: 0)", "", scroll=REVEAL), "r39"),
    "half": (tabs(40, LIST, ROWS, scroll=REVEAL), "r11"),
    "half-row": (tabs(40, "HStack(spacing: 0)", "", scroll=REVEAL), "r11"),
    "middle": (tabs(40, LIST, ROWS, scroll=REVEAL), "r15"),
    "near": (tabs(40, LIST, ROWS, scroll=REVEAL), "r6"),
    "short": (tabs(12, LIST, ROWS, scroll=REVEAL), "r11"),
}
for NAME, (body, kind) in CASES.items():
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp); source = root / "strip.loom"; source.write_text(body)
        pick = lambda row: {"handle": {"name": "pick", "args": [row]}}
        actions = [{"advance": 300}, {"handle": {"name": "pick", "args": ["r0"]}}, {"advance": 400},
                   {"handle": {"name": "pick", "args": [kind]}}, {"advance": 16}, {"advance": 34}, {"advance": 100}, {"advance": 300},
                   {"handle": {"name": "pick", "args": ["r0"]}}, {"advance": 50}, {"advance": 400}]
        source.with_suffix(".mock.json").write_text(json.dumps(dict(width=360, height=36, actions=actions)))
        bundle = root / "0"
        try:
            subprocess.run([swift, "prepare", source, bundle], check=True)
            row = dict(bundle=str(bundle), page=str(source), recorded=True)
            folder = root / "projection/0"; folder.mkdir(parents=True)
            prepare(swift, row, folder, root / "telegram/profile")
            print("CHECK", NAME, json.dumps(pixels.page(row, swift, native, 60, root))[:900], flush=True)
        except Exception as error: print("CHECK", NAME, "FAILED", str(error)[:900], flush=True)
