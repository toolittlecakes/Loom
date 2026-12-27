import re, sys
from pathlib import Path
p, = Path("../app").rglob("entertainment.stickers.test.loom"); s = p.read_text()
blocks = re.split(r'(?m)^(?=test ")', s)
keep = [b for b in blocks[1:] if b.startswith('test "a long installed strip')]
assert len(keep) == 1, len(keep)
p.write_text(blocks[0] + keep[0]); print("TRIM", len(blocks) - 1, "tests to 1")
p = Path("ci-pages/wide.py"); s = p.read_text(); a = "        if a == b: continue\n"
assert s.count(a) == 1
p.write_text(s.replace(a, '''        for side, data in (("swift", a), ("rust", b)): png(keep / f"all-{tag}-{scale}x-{step:03}-{side}.png", w, h, data)
''' + a))
