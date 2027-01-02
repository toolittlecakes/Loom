import os, pathlib, subprocess, sys, tempfile
home = pathlib.Path.home(); link = home / "work-app"; out = home / "out"; raw = home / "raw"; fix = home / "sample"
for d in (out, raw, fix): d.mkdir(exist_ok=True)
def lavfi(src, *a): subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", src, *a], check=True)
x264 = ("-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart")
lavfi("testsrc2=size=1280x960", "-frames:v", "1", fix / "photo.jpg"); lavfi("mandelbrot=size=1280x960", "-frames:v", "1", fix / "photo.png"); lavfi("testsrc=size=640x360:rate=25:duration=3", *x264, fix / "video.mp4")
pages = sys.argv[1:]
for n in range(6):
    for part in (("before", "after"), ("after", "before"))[n % 2]:
        link.unlink(missing_ok=True); link.symlink_to(home / f"work-{part}")
        for page in pages:
            t = tempfile.mkdtemp(); f = raw / f"{page}-{part}-{n}.png"; theme = "--night" if page == "stars.promo" else "--day"
            r = subprocess.run([link / "telegram-macos/packages/TelegramHost/.build/debug/Telegram", "--root", t + "/r", "--sample", fix, theme, "--open", page, "--size", "1000x760", "--wait", str(3 + 2 * n), "--shot", f], capture_output=True, text=True, timeout=120, env=os.environ | {"TG_OFFLINE_SEED_MESSAGES": "1"})
            print("SHOT", page, part, n, r.returncode, f.exists(), flush=True)
for page in pages:
    shots = [raw / f"{page}-{p}-{n}.png" for p in ("before", "after") for n in range(6)]
    label = [x for s in shots if s.exists() for x in ("-label", s.stem, str(s))]
    subprocess.run(["montage", *label, "-resize", "500x", "-tile", "6x", "-geometry", "+4+4", "-quality", "75", out / f"{page}.jpg"])
