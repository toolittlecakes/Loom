import os, pathlib, subprocess, sys, tempfile, time
home = pathlib.Path.home(); link = home / "work-app"; out = home / "out"; out.mkdir(exist_ok=True); tick = os.sysconf("SC_CLK_TCK")
def used(pid): f = open(f"/proc/{pid}/stat").read().rsplit(")", 1)[1].split(); return int(f[11]) + int(f[12])
pages = sys.argv[1:]
for n in range(3):
    for part in (("before", "after"), ("after", "before"))[n % 2]:
        link.unlink(missing_ok=True); link.symlink_to(home / f"work-{part}")
        for page in pages:
            t = tempfile.mkdtemp()
            p = subprocess.Popen([link / "telegram-macos/packages/TelegramHost/.build/debug/Telegram", "--root", t + "/r", "--sample", t, "--day", "--open", page, "--size", "1000x760"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=os.environ | {"TG_OFFLINE_SEED_MESSAGES": "1"})
            for s in (6, 14):
                time.sleep(s - 4 if s == 6 else 4); a = used(p.pid); time.sleep(4); cpu = 100 * (used(p.pid) - a) / tick / 4
                f = out / f"{page}-{part}-{n}-{s}s.png"; subprocess.run(["import", "-window", "root", f]); print("LIVE", page, part, n, s, f"cpu {cpu:.0f}", flush=True)
            p.kill(); p.wait()
for page in pages:
    label = [x for part in ("before", "after") for n in range(3) for s in (6, 14) for f in [out / f"{page}-{part}-{n}-{s}s.png"] for x in ("-label", f.stem, str(f))]
    subprocess.run(["montage", *label, "-resize", "700x", "-tile", "6x", "-geometry", "+4+4", "-quality", "80", out / f"{page}.jpg"])
for f in out.glob("*.png"): f.unlink()
