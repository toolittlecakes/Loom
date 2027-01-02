import concurrent.futures, os, pathlib, re, subprocess, sys, tempfile
sys.path.insert(0, "packages/TelegramHost"); import pages
i, n = map(int, sys.argv[1].split("/")); out = pathlib.Path.home() / "survey"; (out / "shots").mkdir(parents=True, exist_ok=True)
program = pathlib.Path("packages/TelegramHost/.build/debug/Telegram").resolve()
ids = sorted(pages.registry(program.parent)[0])[i::n]; print("PAGES", len(ids), flush=True)
fix = pathlib.Path.home() / "sample"; fix.mkdir(exist_ok=True)
def lavfi(src, *a): subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", src, *a], check=True)
x264 = ("-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart")
lavfi("testsrc2=size=1280x960", "-frames:v", "1", fix / "photo.jpg"); lavfi("mandelbrot=size=1280x960", "-frames:v", "1", fix / "photo.png")
lavfi("testsrc=size=640x360:rate=25:duration=3", *x264, fix / "video.mp4"); lavfi("smptebars=size=400x400:rate=25:duration=2", *x264, fix / "animation.mp4"); lavfi("testsrc=size=400x400:rate=25:duration=5", *x264, fix / "round.mp4")
lavfi("sine=frequency=300:duration=3", "-c:a", "aac", fix / "audio.m4a"); lavfi("sine=frequency=300:duration=3", "-c:a", "libopus", fix / "voice.ogg")
(fix / "readings.csv").write_text("hour,value\n1,20\n2,21\n"); (fix / "sticker.tgs").write_bytes(pathlib.Path("Resources/tgs/birthday_cake.tgs").read_bytes())
subprocess.run(["convert", "-size", "595x842", "xc:white", "-pointsize", "40", "-annotate", "+60+120", "Quarterly Report", fix / "document.pdf"])
print("SAMPLE", {f.name: f.stat().st_size for f in sorted(fix.iterdir())}, flush=True)
def shot(job):
    page, theme = job; home = tempfile.mkdtemp()
    f = out / "shots" / f"{page}-{theme}.png"
    try: r = subprocess.run([program, "--root", home + "/r", "--sample", fix, "--" + theme, "--open", page, "--size", "1000x760", "--wait", "5", "--shot", f, "--tree", f.with_suffix(".json")], capture_output=True, text=True, errors="replace", timeout=60, env=os.environ | {"TG_OFFLINE_SEED_MESSAGES": "1"}); why = r.returncode; log = r.stderr
    except subprocess.TimeoutExpired as e: why, log = "TIMEOUT", (e.stderr or b"").decode(errors="replace")
    fatal = re.findall(r".*(?:Fatal error|panicked|Precondition|Assertion).*", log)[:1]
    return page, theme, why, f.exists(), fatal or [l for l in log.splitlines() if page in l][:1]
with concurrent.futures.ThreadPoolExecutor(4) as pool, open(out / f"shots-{i}.tsv", "w") as t:
    for r in pool.map(shot, [(p, t) for p in ids for t in ("day", "night")]): print(*r, sep="\t", file=t, flush=True)
def survey(name, batch, *flags):
    o = out / f"{name}-{i}-{batch[0]}"; r = subprocess.run([sys.executable, "-B", "packages/TelegramHost/pages.py", *flags, "--jobs", "4", "--output", o, "--only", *batch], capture_output=True, text=True, timeout=5400)
    print(name, batch[0], len(batch), r.returncode, r.stderr[-400:].replace("\n", " "), flush=True)
if len(sys.argv) > 2: sys.exit()
survey("pages.md", ids)
for k in range(0, len(ids), 12):
    try: survey("clicks.tsv", ids[k:k + 12], "--click")
    except subprocess.TimeoutExpired: print("TIMEOUT clicks", ids[k:k + 12], flush=True)
