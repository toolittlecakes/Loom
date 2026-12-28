import json, os, re, struct, subprocess, sys, zlib
from pathlib import Path
swift, native, out = sys.argv[1:]; out = Path(out); base = out / "proof/all"; root = out / "catalog"
sys.path.insert(0, "rust/runtime-proof")
import picture_requests
def add(name):
    seed = zlib.crc32(name.encode()); w = h = 48; px = bytearray()
    for y in range(h):
        for x in range(w):
            a = 255 if 8 <= x < 40 and 8 <= y < 40 else 128 if 4 <= x < 44 and 4 <= y < 44 else 0
            c = [(seed >> 8 * k & 255) ^ (x * 3 if k == 0 else y * 3 if k == 1 else (x + y)) & 127 for k in range(3)]
            px += bytes([v * a // 255 for v in c] + [a])
    for mode in ("day", "night"):
        (root / mode).mkdir(parents=True, exist_ok=True)
        (root / mode / name.encode().hex()).write_bytes(b"LPIB" + struct.pack("<IId", w, h, 2.0) + px)
known = {"icon.searchField", "icon.searchClear"}
for line in open(base / "results.jsonl"):
    row = json.loads(line)
    if not row["recorded"]: continue
    try: asked = picture_requests.page_requests(row, base)
    except (OSError, ValueError) as error: print("CATALOG failed", row["page"], error, flush=True); continue
    named = {r["name"] for r in asked["requests"]}; inline = set(asked["inline"])
    print("CATALOG", Path(row["page"]).stem, "pictures", sorted(named), "in lines", sorted(inline), flush=True)
    known |= {n for n in named | inline if n.startswith(("icon.", "theme:", "peer:", "peerCall:")) or n in inline and ":" not in n and 0 < len(n.encode()) <= 120}
for mode in ("day", "night"): (root / mode).mkdir(parents=True, exist_ok=True)
for n in known: add(n)
rows = [json.loads(l) for l in open(base / "results.jsonl")]; final = {}
import pixels
app = Path("../app").resolve()
import animation_catalog, shutil
staged = out / "animations"; shutil.rmtree(staged, ignore_errors=True); animation_catalog.prepare(app / "Resources", staged)
env = dict(os.environ, LOOM_PROOF_SLOT_ROOT=str(staged), LOOM_PROOF_SLOT_ONCE=pixels.animation_defaults(app), LOOM_PROOF_PICTURE_CATALOG=str(root), WIDE_FRAMES=str(out / "frames"))
for turn in range(8):
    manifest = base / "results.jsonl" if turn == 0 else base / f"again.jsonl"
    if turn: manifest.write_text("".join(json.dumps(r) + "\n" for r in rows))
    target = out / f"pixels{turn}.jsonl"; target.unlink(missing_ok=True)
    subprocess.run(["python3", "-B", "ci-pages/wide.py", manifest, swift, native, target, "--no-swift-frames", "--jobs", "3", "--timeout", "2400"], env=env, check=False)
    again = set(); fresh = set()
    for line in open(target):
        r = json.loads(line); final[r["page"]] = r
        for n in re.findall(r'missing picture \\*"([^"\\\n]+)|picture (\S+?): Resource', line):
            n = n[0] or n[1]
            if n not in known: fresh.add(n); again.add(r["page"])
    print("TURN", turn, "new pictures", sorted(fresh), flush=True)
    if not fresh: break
    for n in fresh: add(n)
    known |= fresh; rows = [r for r in rows if r["page"] in again]
for p, r in final.items(): print("RESULT", Path(p).stem, json.dumps(r)[:6000], flush=True)
(out / "pixels.jsonl").write_text("".join(json.dumps(r) + "\n" for r in final.values()))
