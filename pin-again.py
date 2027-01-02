import concurrent.futures, os, pathlib, subprocess, sys, tempfile
home = pathlib.Path.home(); link = home / "work-app"; out = home / "out"; out.mkdir(exist_ok=True)
pages = """alerts.loom_app_error calendar.picker calls.participant.photos calls.settings channel.create chat.screen input.password instantPage.instantView media.video_editor settings.appearance settings.autoremove settings.folders.icon settings.general settings.language settings.litemode settings.root storage.usage stories.stealthmode widget.emptychat """.split()
def use(part): link.unlink(missing_ok=True); link.symlink_to(home / f"work-{part}"); return link / "telegram-macos"
what = sys.argv[1]
if what == "particles":
    for n in range(8):
        for part in (("before", "after"), ("after", "before"))[n % 2]:
            root = use(part); program = root / "packages/TelegramHost/.build/debug/Telegram"
            for page in ("stars.giftsabout", "scene.premium.star", "peerinfo.agentpicker"):
                t = tempfile.mkdtemp(); f = out / f"{page}-{part}-{n}.png"
                subprocess.run([program, "--root", t + "/r", "--sample", t, "--day", "--open", page, "--size", "1000x760", "--wait", str(3 + n), "--shot", f], capture_output=True, timeout=90, env=os.environ | {"TG_OFFLINE_SEED_MESSAGES": "1"}); print("SHOT", f.name, f.exists(), flush=True)
else:
    k = int(what); mine = pages[k::3]; print("PAGES", *mine, flush=True)
    for n in range(3):
        for part in (("before", "after"), ("after", "before"))[n % 2]:
            root = use(part); o = out / f"clicks-{part}-{n}"
            r = subprocess.run([sys.executable, "-B", "packages/TelegramHost/pages.py", "--click", "--jobs", "2", "--output", o, "--only", *mine], cwd=root, capture_output=True, text=True, timeout=5400)
            print("DONE", part, n, r.returncode, r.stderr[-300:], flush=True)
            for l in o.read_text(errors="replace").splitlines(): print(f"CLICK\t{part}\t{n}\t{l}", flush=True)
