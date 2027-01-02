import concurrent.futures, os, pathlib, re, subprocess, sys, tempfile
sys.path.insert(0, "packages/TelegramHost"); import pages
i, n = map(int, sys.argv[1].split("/")); out = pathlib.Path.home() / "survey"; (out / "shots").mkdir(parents=True, exist_ok=True)
program = pathlib.Path("packages/TelegramHost/.build/debug/Telegram").resolve()
ids = sorted(pages.registry(program.parent)[0])[i::n]; print("PAGES", len(ids), flush=True)
def shot(job):
    page, theme = job; home = tempfile.mkdtemp()
    f = out / "shots" / f"{page}-{theme}.png"
    try: r = subprocess.run([program, "--root", home + "/r", "--sample", home, "--" + theme, "--open", page, "--size", "1000x760", "--wait", "5", "--shot", f, "--tree", f.with_suffix(".json")], capture_output=True, text=True, errors="replace", timeout=60, env=os.environ | {"TG_OFFLINE_SEED_MESSAGES": "1"}); why = r.returncode; log = r.stderr
    except subprocess.TimeoutExpired as e: why, log = "TIMEOUT", (e.stderr or b"").decode(errors="replace")
    fatal = re.findall(r".*(?:Fatal error|panicked|Precondition|Assertion).*", log)[:1]
    return page, theme, why, f.exists(), fatal or [l for l in log.splitlines() if page in l][:1]
with concurrent.futures.ThreadPoolExecutor(4) as pool, open(out / f"shots-{i}.tsv", "w") as t:
    for r in pool.map(shot, [(p, "day") for p in ids]): print(*r, sep="\t", file=t, flush=True)
def survey(name, batch, *flags):
    o = out / f"{name}-{i}-{batch[0]}"; r = subprocess.run([sys.executable, "-B", "packages/TelegramHost/pages.py", *flags, "--jobs", "4", "--output", o, "--only", *batch], capture_output=True, text=True, timeout=5400)
    print(name, batch[0], len(batch), r.returncode, r.stderr[-400:].replace("\n", " "), flush=True)
survey("pages.md", ids)
for k in range(0, len(ids), 12):
    try: survey("clicks.tsv", ids[k:k + 12], "--click")
    except subprocess.TimeoutExpired: print("TIMEOUT clicks", ids[k:k + 12], flush=True)
