import os, pathlib, subprocess, sys, tempfile
home = pathlib.Path.home(); link = home / "work-app"; out = home / "out"; raw = home / "raw"; out.mkdir(exist_ok=True); raw.mkdir(exist_ok=True)
pages = sys.argv[1:]
for n in range(6):
    for part in (("before", "after"), ("after", "before"))[n % 2]:
        link.unlink(missing_ok=True); link.symlink_to(home / f"work-{part}")
        for page in pages:
            t = tempfile.mkdtemp(); f = raw / f"{page}-{part}-{n}.png"
            r = subprocess.run([link / "telegram-macos/packages/TelegramHost/.build/debug/Telegram", "--root", t + "/r", "--sample", t, "--day", "--open", page, "--size", "1000x760", "--wait", str(2 + 2 * n), "--shot", f], capture_output=True, text=True, timeout=120, env=os.environ | {"TG_OFFLINE_SEED_MESSAGES": "1"})
            print("SHOT", page, part, n, r.returncode, f.exists(), "|", " ; ".join(l for l in r.stderr.splitlines() if "missing" in l)[:300], flush=True)
for page in pages:
    shots = [raw / f"{page}-{p}-{n}.png" for p in ("before", "after") for n in range(6) if (raw / f"{page}-{p}-{n}.png").exists()]
    subprocess.run(["montage", *shots, "-resize", "500x", "-tile", "6x", "-geometry", "+4+4", "-background", "red", "-quality", "75", out / f"{page}.jpg"])
