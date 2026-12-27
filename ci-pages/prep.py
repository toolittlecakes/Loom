import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, "rust/runtime-proof")
import corpus
swift, app, wanted = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[3:]
os.environ.update(TZ="UTC", LC_ALL="C")
base = corpus.OUT / "proof/all"
base.mkdir(parents=True, exist_ok=True)
part, parts = map(int, os.environ["SHARD"].split("/"))
only = Path("ci-pages/only"); only = set(only.read_text().split()) if only.exists() else None
pages = [p for p in sorted(corpus.telegram(app, base / "telegram")) if only is None or p.name.removesuffix(".loom") in only][part::parts]
print("PAGES", len(pages))
def one(pair):
    index, path = pair
    bundle = base / "bundles" / str(index)
    env = dict(os.environ, LOOM_PROOF_PROFILE=str(base / "telegram/profile"))
    row = dict(page=str(path), bundle=str(bundle), recorded=False, same=False)
    try:
        corpus.prepare_fixture(swift, path, bundle, env, base)
        subprocess.run([swift, "record", bundle], env=env, stdout=open(base / f"{path.stem}.tsv", "wb"), stderr=subprocess.PIPE, check=True, timeout=600)
        row.update(recorded=True, same=True)
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
        row["error"] = (error.stderr or b"").decode(errors="replace")[-1500:]
    print("RECORD", path.stem, row["recorded"], (bundle / "steps").read_text() if (bundle / "steps").exists() else "", row.get("error", "")[:600], flush=True)
    return row
with ThreadPoolExecutor(3) as workers:
    rows = list(workers.map(one, enumerate(pages)))
(base / "results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
