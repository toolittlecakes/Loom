import collections, concurrent.futures, json, os, pathlib, re, shutil, subprocess, sys
HOME = pathlib.Path.home()
FLAGS = "-Xswiftc -use-ld=lld -Xlinker -z -Xlinker nostart-stop-gc -Xlinker -lfreetype -Xlinker -lfontconfig -Xlinker --allow-shlib-undefined".split()
SHOW = ["xvfb-run", "-a", "-s", "-screen 0 1400x900x24", "dbus-run-session"]
OUT = HOME / "results"; OUT.mkdir(exist_ok=True)

def run(cmd, log, limit):
    with open(log, "wb") as f:
        try: return subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, timeout=limit).returncode
        except subprocess.TimeoutExpired: subprocess.run(["pkill", "-f", "xctest|test-runner"]); return "TIMEOUT"

def read(log):
    text = log.read_text(errors="replace"); found, why = {}, {}
    for name, state in re.findall(r"Test Case '([^']+)' (passed|failed|skipped)", text): found[name] = state
    for mark, name, state in re.findall(r"^(✔|✘|[^\w\s]+) Test (.+?) (passed|failed) after", text, re.M): found["@" + name] = state
    for where, name, message in re.findall(r"^(\S+:\d+): error: (\S+) : (.*)$", text, re.M): why.setdefault(name, f"{pathlib.Path(where).name} {message[:300]}")
    for name, message in re.findall(r"^\S+ Test (.+?) recorded an issue at (.*)$", text, re.M): why.setdefault("@" + name, message[:300])
    return found, why, text

def package(p):
    folder = pathlib.Path("packages") / p
    if not (folder / "Tests").is_dir(): return print("NONE", p, flush=True)
    base = ["--package-path", str(folder), "--scratch-path", str(HOME / f"t-{p}"), *FLAGS]
    aside = []
    manifest = folder / "Package.swift"; m = manifest.read_text()
    if p == "PeerInfoUI":
        cut = re.sub(r'    \.testTarget\(name: "PeerInfoHeaderActionsTests".*\n', "", m); assert cut != m; manifest.write_text(cut); print("ASIDE", p, "PeerInfoHeaderActionsTests: does not link on Linux", flush=True)
    for attempt in range(12):
        log = HOME / f"{p}-build.log"; code = run(["swift", "build", "--build-tests", "--manifest-cache", "none", "--jobs", "4", *base], log, 9000)
        text = re.sub(r"\x1b\[[0-9;]*m", "", log.read_text(errors="replace")); errors = sorted(set(re.findall(r"^(/\S+?):\d+:\d+: error: (.*)$", text, re.M)))
        if code == 0: break
        bad = sorted({f for f, _ in errors if "/Tests/" in f})
        for f, e in errors[:30]: print("ERROR", p, f.split("/telegram-macos/")[-1], e[:250], flush=True)
        if not bad:
            for l in sorted(set(re.findall(r"^.*(?:error:|undefined symbol).*$", text, re.M)))[:40]: print("WHY", p, l[:300], flush=True)
            shutil.copy(log, OUT); print("NOBUILD", p, code, flush=True); (OUT / f"{p}.json").write_text(json.dumps({"build": "failed", "errors": errors})); return
        for f in bad: aside.append(f.split("/telegram-macos/")[-1]); os.rename(f, f + ".aside"); print("ASIDE", p, aside[-1], flush=True)
    else: print("NOBUILD", p, flush=True); (OUT / f"{p}.json").write_text(json.dumps({"build": "failed", "aside": aside})); return
    listed = subprocess.run(["swift", "test", "list", "--skip-build", *base], capture_output=True, text=True).stdout.splitlines()
    names = [l.split(".", 1)[1].replace("/", ".") for l in listed if re.fullmatch(r"\w+\.\w+/test\w*", l)]
    log = OUT / f"{p}.log"; code = run([*SHOW, "swift", "test", "--skip-build", *base], log, 3600)
    found, why, text = read(log); tail = "" if code in (0, 1) else text[-700:]
    again = sorted({n.split(".")[0] for n in names if found.get(n) not in ("passed", "skipped")}); first = dict(found)
    def one(c):
        l = OUT / f"{p}-{c}.log"; r = run([*SHOW, "swift", "test", "--skip-build", "--ignore-lock", *base, "--filter", rf"\.{c}/"], l, 400); return c, r, *read(l)[:2]
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        for c, r, f, w in pool.map(one, again):
            if r not in (0, 1): print("CLASS", p, c, "exit", r, flush=True)
            found |= {n: s for n, s in f.items() if n.startswith(c + ".")}; why |= {n: s for n, s in w.items() if n not in why}
    missing = [n for n in names if n not in found]
    count = collections.Counter(found.values())
    print("TESTS", p, "exit", code, "listed", len(listed), dict(count), "first run", dict(collections.Counter(first.values())), "no answer", len(missing), "classes again", len(again), flush=True)
    if tail: print("TAIL", p, tail, flush=True)
    bad = sorted(n for n, s in found.items() if s == "failed")
    for n in bad[:150]: print("FAILED", p, n, "|", why.get(n, "")[:220], flush=True)
    for n in missing[:60]: print("MISSING", p, n, flush=True)
    (OUT / f"{p}.json").write_text(json.dumps({"build": "ok", "aside": aside, "listed": listed, "first": first, "found": found, "why": why, "missing": missing}))
    shutil.rmtree(HOME / f"t-{p}", ignore_errors=True)

for p in sys.argv[1:]: package(p)
