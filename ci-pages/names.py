import base64, gzip, json
from pathlib import Path
base = Path(__file__).resolve().parents[1] / "out/proof/all"
if not base.is_dir(): base = Path(__file__).resolve().parents[2] / "out/proof/all"
for at, line in enumerate(open(base / "results.jsonl")):
    row = json.loads(line); name = Path(row["page"]).stem
    f = base / "projection" / str(at) / "steps.gz"
    if not f.is_file(): print("STEPS", name, "missing", f); continue
    seen = {}
    for raw in gzip.open(f, "rb"):
        p = raw.rstrip(b"\n").split(b"\t")
        if len(p) > 3 and p[2] == b"step" and p[0].isdigit():
            try: seen.setdefault(int(p[0]), base64.b64decode(p[3][1:] + b"==").decode(errors="replace"))
            except Exception: pass
    for n in sorted(seen): print("STEP", name, n, seen[n][:160], flush=True)
