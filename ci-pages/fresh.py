import hashlib, json, os, subprocess, sys, time
from pathlib import Path
store = Path(sys.argv[1]) / "rust/manifest.json"; out = Path(sys.argv[1])
old = json.loads(store.read_text()) if store.exists() else {}
new = {}; changed = []
for name in subprocess.run(["git", "ls-files", "-z"], capture_output=True, check=True).stdout.decode().split("\0"):
    if not name or not os.path.isfile(name) or os.path.islink(name): continue
    new[name] = hashlib.md5(open(name, "rb").read()).hexdigest()
    if old.get(name) == new[name]: os.utime(name, (1577836800, 1577836800))
    else: changed.append(name); os.utime(name)
gone = [n for n in old if n not in new]
swift = [n for n in changed + gone if n.endswith((".swift", ".h", ".c", ".modulemap")) or n.startswith("Sources/")]
print("FRESH", len(new), "files,", len(changed), "changed,", len(gone), "gone, swift", len(swift), changed[:12], flush=True)
keep = out / "swift/keep-recorder"
keep.unlink(missing_ok=True)
if old and not swift: keep.parent.mkdir(parents=True, exist_ok=True); keep.touch()
store.parent.mkdir(parents=True, exist_ok=True); (out / "rust/manifest.next").write_text(json.dumps(new))
