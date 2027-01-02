# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow","numpy"]
# ///
import json, os, re, sys
from pathlib import Path
import numpy as np
from PIL import Image
b, a = Path("before"), Path("after"); out = Path("pairs"); out.mkdir(exist_ok=True)
clean = lambda s: re.sub(r"0x[0-9a-f]+|page\.[a-z0-9]{9,}|\d{1,2}:\d\d(:\d\d)?( [AP]M)?|/tmp/\w+|\d+\.\d+ ?s\b", "#", s)
x, y = ({p.name: p for p in (d / "shots").glob("*.png")} for d in (b, a))
part = int(os.environ["SHARD"])
print("COUNT", len(x), len(y)); print("ONLYBEFORE", *sorted(x.keys() - y.keys())); print("ONLYAFTER", *sorted(y.keys() - x.keys()))
same = times = 0; changed = []
for n in sorted(x.keys() & y.keys())[part::6]:
    p, q = Image.open(x[n]).convert("RGB"), Image.open(y[n]).convert("RGB")
    if p.size != q.size: changed.append((10**9, n, f"size {p.size} {q.size}", p, q)); continue
    d = abs(np.asarray(p).astype(int) - np.asarray(q).astype(int)).max(2) > 24
    hours = d[200:790, 130:582].sum()
    if d.any() and hours == d.sum(): times += 1; print("TIMES", n, int(hours))
    elif d.any(): ys, xs = np.where(d); changed.append((int(d.sum()), n, f"box {xs.min()} {ys.min()} {xs.max()} {ys.max()}", p.copy(), q.copy()))
    else: same += 1
print("SAMEPICTURES", same, "ONLYTIMES", times)
for k, n, why, p, q in sorted(changed, key=lambda c: -c[0]):
    print("PICTURE", n, k, why)
    if k > 60: w = Image.new("RGB", (p.width + q.width + 8, max(p.height, q.height)), "red"); w.paste(p, (0, 0)); w.paste(q, (p.width + 8, 0)); w = w.reduce(2); w.save(out / (n[:-4] + ".jpg"), quality=70)
def leaves(v, path=""):
    if isinstance(v, dict): return [l for k, c in v.items() for l in leaves(c, f"{path}.{k}")]
    if isinstance(v, list): return [l for c in v for l in leaves(c, path + "[]")]
    return [] if path.endswith(".path") else [f"{path}={clean(str(v))}"]
trees = 0
for p in sorted((b / "shots").glob("*.json"))[part::6]:
    q = a / "shots" / p.name
    if not q.exists(): continue
    try: u, v = (leaves(json.loads(f.read_text())) for f in (p, q))
    except ValueError: print("BADTREE", p.name); continue
    from collections import Counter
    u, v = Counter(u), Counter(v)
    if u == v: trees += 1
    else: print("TREE", p.stem, sum((u - v).values()), sum((v - u).values()), "|", *[("-" + k)[-90:] for k in list((u - v))[:3]], "|", *[("+" + k)[-90:] for k in list((v - u))[:3]])
print("SAMETREES", trees)
if part: sys.exit()
def lines(d):
    return {(re.split(r"-\d+(-|\.)", f.name)[0], clean(l).strip()) for f in d.iterdir() if f.is_file() for l in f.read_text(errors="replace").splitlines()}
u, v = lines(b), lines(a); from collections import Counter; print("LINES", Counter(l[0] for l in u), Counter(l[0] for l in v)); print("SAMPLE", *[l for l in sorted(u) if l[0].startswith("clicks")][:4], sep="\n  ")
for l in sorted(u - v): print("-", *l)
for l in sorted(v - u): print("+", *l)
