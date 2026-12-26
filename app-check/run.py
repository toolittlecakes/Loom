import hashlib, json, os, pathlib, subprocess, sys
base, patch, out = map(pathlib.Path, sys.argv[1:4])
out.mkdir(parents=True, exist_ok=True)
exe = "LoomDesktop.exe" if os.name == "nt" else "LoomDesktop"
S = "Benchmarks/LoomLayoutBench/Scenes/Scenarios/"; D = "Tests/Fixtures/demos/"
names = ["Anna", "Boris", "Clara", "Dmitri", "Elena", "Felix"]
items = [{"id": i, "photo": f"p{i}", "hue": i * 23 % 360, "video": i % 5 == 0, "duration": "0:1" + str(i % 10)} for i in range(80)]
stories = [{"id": i, "name": names[i % 6], "hue": i * 41 % 360, "count": 1 + i % 5, "unseen": i % 4, "loading": False} for i in range(24)]
chats = [{"id": i, "title": f"{names[i % 6]} {i}", "hue": i * 31 % 360, "online": i % 3 == 0, "secret": i % 7 == 0, "verified": i % 5 == 0, "muted": i % 4 == 0,
          "text": f"Message number {i}", "time": f"12:{i % 60:02}", "unread": i * 3 % 11} for i in range(60)]
for name, state in (("profile", {"items": items}), ("stories", {"stories": stories, "chats": chats})):
    (out / f"{name}.mock.json").write_text(json.dumps({"state": state}))
def scroll(x, y, d, n): return sum((["--scroll", f"{x},{y},0,{d}", "--wait", "0.05"] for _ in range(n)), [])
warm = lambda x, y: scroll(x, y, -15, 14) + scroll(x, y, 15, 14)
runs = {}
for n in (0, 4, 9, 15): runs[f"profile-{n}"] = (S + "profile-parallax.loom", ["--mock", str(out / "profile.mock.json"), "--size", "420x700"] + warm(200, 500) + scroll(200, 500, -15, n))
for n in (0, 2, 4, 7): runs[f"stories-{n}"] = (S + "stories-collapse.loom", ["--mock", str(out / "stories.mock.json"), "--size", "420x700"] + warm(200, 500) + scroll(200, 500, -15, n))
runs["dashboard"] = (D + "dashboard.loom", ["--size", "520x760"] + warm(250, 500))
runs["showcase"] = (D + "showcase.loom", ["--size", "520x900"] + warm(250, 500) + ["--wait", "0.1"])
runs["premium"] = (D + "premium.loom", ["--size", "480x760"] + warm(240, 400))
runs["todo"] = (D + "todo.loom", ["--size", "480x600", "--click", "150,70", "--type", "Test the engine", "--key", "enter", "--wait", "0.15"])
runs["pebblemill"] = (D + "games/pebblemill.loom", ["--size", "800x600", "--key", "right", "--key", "up", "--key", "space", "--wait", "1", "--wait", "1"])
bad = 0
for name, (screen, args) in runs.items():
    sums = []
    for kind, root in (("base", base), ("patch", patch)):
        shot = out / f"{name}-{kind}.png"
        r = subprocess.run([str(root / exe), screen, *args, "--shot", str(shot)], capture_output=True, text=True, timeout=180)
        sums.append(hashlib.sha256(shot.read_bytes()).hexdigest() if shot.exists() else None)
        if r.returncode or r.stderr.strip(): print("  ", name, kind, r.returncode, r.stderr.strip()[-300:])
    same = sums[0] is not None and sums[0] == sums[1]
    bad += not same
    print("SHOT", name, "same" if same else "DIFFERENT", sums[1] and sums[1][:12], flush=True)
print("RESULT", len(runs) - bad, "of", len(runs), "same")
