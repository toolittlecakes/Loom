import json, os, pathlib, subprocess, tempfile
home = pathlib.Path.home(); link = home / "work-app"; out = home / "out"; out.mkdir(exist_ok=True)
def walk(v, path=""):
    if isinstance(v, dict):
        if "frame" in v: print("  ", path[-60:], v.get("id"), v.get("kind", v.get("type")), v["frame"], v.get("visible"), json.dumps(v.get("layout"))[:300])
        for k, c in v.items(): walk(c, f"{path}.{k}")
    elif isinstance(v, list):
        for i, c in enumerate(v): walk(c, f"{path}[{i}]")
for n in range(3):
    for part in ("fixed",):
        link.unlink(missing_ok=True); link.symlink_to(home / f"work-{part}")
        for page in ("model.viewer", "model.preview.bubble", "model.scene"):
            t = tempfile.mkdtemp(); f = out / f"{page}-{part}-{n}.png"
            subprocess.run([link / "telegram-macos/packages/TelegramHost/.build/debug/Telegram", "--root", t + "/r", "--sample", t, "--day", "--open", page, "--size", ["1000x760", "1200x900", "1000x760"][n], "--wait", "5", "--shot", f, "--tree", f.with_suffix(".json")], capture_output=True, timeout=90, env=os.environ | {"TG_OFFLINE_SEED_MESSAGES": "1"})
            print("SHOT", f.name, f.exists(), flush=True)
            if page == "model.viewer" and n < 2: print("TREE", part, n); walk(json.loads(f.with_suffix(".json").read_text()))
