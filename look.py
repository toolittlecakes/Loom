import os, pathlib, subprocess, sys, tempfile, time
HOST = pathlib.Path.home() / "work-app/telegram-macos/packages/TelegramHost"
SHOTS = pathlib.Path.home() / "shots"
SAMPLE = tempfile.mkdtemp()
TICK = os.sysconf("SC_CLK_TCK")

def sh(*a): return subprocess.run(list(map(str, a)), capture_output=True, text=True).stdout

class App:
    def __init__(self, name, **env):
        self.log = open(SHOTS / f"{name}.log", "wb")
        self.p = subprocess.Popen([HOST / ".build/debug/Telegram", "--sample", SAMPLE], cwd=HOST, stdout=self.log, stderr=self.log, env=os.environ | env)
        self.name, self.n = name, 0
        time.sleep(float(os.environ.get("LOOK_WAIT", 12)))
        self.x, self.y = 250, 130
    def click(self, x, y, button=1, wait=1.5):
        sh("xdotool", "mousemove", self.x + x, self.y + y); time.sleep(.3)
        sh("xdotool", "mousedown", button); time.sleep(.08); sh("xdotool", "mouseup", button); time.sleep(wait)
    def wheel(self, x, y, n): sh("xdotool", "mousemove", self.x + x, self.y + y, "click", "--repeat", abs(n), "--delay", 30, 5 if n > 0 else 4); time.sleep(1.5)
    def key(self, *k, wait=1.0): sh("xdotool", "key", *k); time.sleep(wait)
    def type(self, t, wait=1.5): sh("xdotool", "type", "--delay", 60, t); time.sleep(wait)
    def cpu(self, seconds=4):
        def used():
            f = open(f"/proc/{self.p.pid}/stat").read().rsplit(")", 1)[1].split(); return int(f[11]) + int(f[12])
        a, t = used(), time.time(); time.sleep(seconds); return 100 * (used() - a) / TICK / (time.time() - t)
    def rss(self): return int(next(l for l in open(f"/proc/{self.p.pid}/status") if l.startswith("VmRSS")).split()[1]) // 1024
    def fds(self): return len(os.listdir(f"/proc/{self.p.pid}/fd"))
    def shot(self, label, rest=True):
        if self.p.poll() is not None: print("GONE", self.name, label, self.p.returncode, flush=True); sys.exit(1)
        self.n += 1
        c = self.cpu() if rest else -1
        size = self.log.tell(); 
        sh("import", "-window", "root", "-crop", "900x662+250+111", "+repage", SHOTS / f"{self.name}-{self.n:02d}-{label}.png")
        print(f"SEE {self.name} {self.n:02d} {label}: cpu {c:.0f} rss {self.rss()} fds {self.fds()} log {os.path.getsize(self.log.name)}", flush=True)
    def end(self): self.p.terminate(); self.p.wait(20)

def rows(name, ys, scroll=0):
    a = App(name)
    a.click(245, 600, wait=3)
    if scroll: a.wheel(120, 300, scroll)
    a.shot("root", rest=False)
    for i, y in enumerate(ys):
        a.click(110, y, wait=3); a.shot(f"row{i+1}", rest=False)
        a.wheel(590, 400, 40); a.shot(f"row{i+1}-end", rest=False)
    a.end()

def settings1(): rows("settings1", (135, 200, 292, 353, 404, 445, 486, 527))
def settings2(): rows("settings2", [80 + 41 * i for i in range(12)], 60)

def windows():
    a = App("windows", TG_OFFLINE_SEED_MESSAGES="1")
    a.click(150, 125, wait=3)
    a.click(817, 604, wait=5); a.shot("emoji"); a.key("Escape")
    a.click(331, 604); a.shot("attach", rest=False); a.click(380, 487, wait=3); a.shot("poll", rest=False); a.key("Escape", wait=2)
    a.click(331, 604); a.click(390, 543, wait=4); a.shot("location"); a.key("Escape", wait=2)
    a.click(331, 604); a.click(390, 571, wait=4); a.shot("article"); a.key("Escape", wait=2)
    a.click(873, 32); a.shot("more", rest=False); a.key("Escape")
    a.click(822, 32); a.type("note", wait=3); a.shot("chat-search"); a.key("Escape"); a.key("Escape")
    a.click(150, 195, button=3); a.shot("chat-menu", rest=False); a.key("Escape")
    a.click(271, 24); a.shot("new", rest=False); a.key("Escape")
    a.click(119, 600, wait=2); a.shot("calls"); a.click(150, 380, wait=3); a.shot("new-call", rest=False); a.key("Escape", wait=2)
    a.click(56, 600, wait=2); a.shot("contacts"); a.click(269, 24, wait=3); a.shot("new-contact", rest=False); a.key("Escape")
    a.end()

def dictation(name, words, then):
    a = App(name, TG_DICTATION_WORDS=words)
    a.click(150, 265, wait=5); a.click(150, 265, wait=3); a.click(560, 604)
    a.type("Milk"); a.key("ctrl+r", wait=1.5); a.shot("dictating", rest=False)
    then(a)
    a.end()

def trash():
    def then(a):
        a.type(", eggs"); a.shot("typed", rest=False)
        a.click(331, 604, wait=2); a.shot("after-trash", rest=False)
    dictation("trash", "60:late", then)
def failure():
    def then(a):
        a.type(", eggs"); a.shot("typed", rest=False)
        time.sleep(9); a.shot("after-failure", rest=False)
    dictation("failure", "11:!", then)
def clean():
    def then(a):
        time.sleep(3); a.shot("first-word", rest=False)
        a.click(500, 604); a.shot("caret", rest=False)
        a.click(331, 604, wait=2); a.shot("after-trash", rest=False)
    dictation("clean", "3:bread", then)

def scoutprivacy():
    a = App("scoutprivacy"); a.click(245, 600, wait=3)
    for i, y in enumerate((292, 353, 404, 445, 486)):
        a.click(110, y, wait=2); a.shot(f"row{i}", rest=False)
    a.end()
def scoutprofile():
    a = App("scoutprofile"); a.click(56, 600, wait=2); a.shot("contacts", rest=False)
    a.click(150, 265, wait=3); a.shot("chat", rest=False)
    a.click(560, 32, wait=3); a.shot("profile", rest=False); a.wheel(590, 400, 40); a.shot("profile-end", rest=False)
    a.click(873, 32, wait=2); a.shot("corner", rest=False)
    a.end()

def scoutdrafts():
    a = App("scoutdrafts"); a.click(245, 600, wait=3); a.click(110, 486, wait=3)
    for i in range(4): a.wheel(590, 400, 12); a.shot(f"scroll{i}", rest=False)
    a.wheel(590, 400, 80); a.shot("end", rest=False)
    a.end()
def scoutedit():
    a = App("scoutedit"); a.click(56, 600, wait=2); a.click(150, 125, wait=3); a.click(873, 32, wait=2)
    a.click(696, 51, wait=3); a.shot("edit", rest=False); a.wheel(450, 400, 20); a.shot("edit-end", rest=False); a.key("Escape", wait=2)
    a.click(873, 32, wait=2); a.click(696, 79, wait=3); a.shot("info", rest=False)
    a.click(873, 32, wait=2); a.shot("info-corner", rest=False)
    a.end()

def drafts():
    a = App("drafts"); a.click(245, 600, wait=3); a.click(110, 486, wait=3); a.wheel(590, 400, 80)
    a.click(413, 480, wait=1.5); a.shot("asked", rest=False)
    a.key("Return", wait=.4); a.shot("waiting", rest=False); time.sleep(1.2); a.shot("answered", rest=False); time.sleep(1); a.shot("later", rest=False)
    a.end()
def profile(name):
    a = App(name); time.sleep(6); a.click(56, 600, wait=3); a.click(56, 600, wait=2); a.click(150, 125, wait=3); a.click(873, 32, wait=2); a.click(696, 79, wait=3); return a
def answer(a):
    a.shot("asked", rest=False); a.key("Return", wait=.5); a.shot("waiting", rest=False); time.sleep(.9); a.shot("answered", rest=False); time.sleep(1.2); a.shot("later", rest=False); a.end()
def contact():
    a = profile("contact"); a.click(873, 32, wait=2); a.click(386, 529, wait=1.5); answer(a)
def menu():
    a = profile("menu"); a.click(749, 251, wait=2); a.shot("more", rest=False); a.end()

def appearance():
    a = App("appearance"); time.sleep(6); a.click(245, 600, wait=3); a.wheel(120, 300, 12); a.shot("list", rest=False); a.wheel(120, 300, 60); a.shot("list-end", rest=False); a.wheel(120, 300, -200)
    a.click(150, 65, wait=2); a.type("Appearance", wait=3); a.shot("found", rest=False)
    a.click(120, 120, wait=4); a.shot("page", rest=False); a.wheel(590, 400, 10); a.shot("page2", rest=False); a.wheel(590, 400, 60); a.shot("page3", rest=False)
    a.end()

def desktop(name):
    a = App(name); time.sleep(6); a.click(245, 600, wait=3); a.click(150, 65, wait=2); a.type("Appearance", wait=3); a.click(120, 120, wait=4)
    a.wheel(590, 400, 60); a.click(463, 238, wait=6); a.shot("skin", rest=False); return a
def alice(name):
    a = desktop(name); a.key("Escape", wait=1); a.key("Escape", wait=1); a.key("Escape", wait=2); a.shot("closed", rest=False)
    a.key("ctrl+k", wait=2); a.type("Alice", wait=3); a.shot("search", rest=False); a.key("Return", wait=4); a.shot("chat", rest=False); return a
def skin1():
    a = alice("skin1"); a.click(420, 22, wait=4); a.shot("title", rest=False); a.wheel(450, 400, 40); a.shot("title-end", rest=False); a.end()
def skin2():
    a = alice("skin2"); a.click(880, 22, wait=2); a.shot("corner", rest=False); a.key("Escape", wait=1); a.click(845, 22, wait=2); a.shot("corner2", rest=False); a.end()

def page(name):
    a = alice(name); a.click(420, 22, wait=4); a.wheel(450, 400, 40); return a
def modal():
    a = page("modal"); a.click(450, 508, wait=25); a.shot("edit", rest=False); a.wheel(450, 400, 40); a.shot("edit-end", rest=False); a.click(380, 517, wait=1.5); answer(a)
def row():
    a = page("row"); a.click(450, 550, wait=1.5); answer(a)

def scoutstory():
    a = App("scoutstory", TG_OFFLINE_SEED_STORIES="1"); time.sleep(4); a.shot("root", rest=False)
    a.click(60, 75, wait=4); a.shot("click-a", rest=False); a.key("Escape", wait=2)
    a.wheel(150, 250, -10); a.shot("pulled", rest=False)
    a.click(40, 75, wait=4); a.shot("click-b", rest=False); a.key("Escape", wait=2)
    a.click(150, 24, wait=4); a.shot("click-c", rest=False); a.key("Escape", wait=2)
    a.end()

def stories(name):
    a = App(name, TG_OFFLINE_SEED_STORIES="1"); time.sleep(4); a.wheel(150, 250, -10); a.click(95, 75, wait=2); a.key("space", wait=1.5); return a
def scoutviewer():
    a = stories("scoutviewer"); a.shot("one", rest=False)
    for n in ("two", "three", "four"): a.key("Right", wait=1.2); a.key("space", wait=1.2); a.shot(n, rest=False)
    a.end()
def scoutcaption():
    a = stories("scoutcaption"); a.shot("folded", rest=False)
    for y in (560, 530, 500): a.click(400, y, wait=2); a.shot(f"click-{y}", rest=False)
    a.end()

def clip(): return subprocess.run(["xclip", "-o", "-selection", "clipboard"], capture_output=True, text=True, timeout=5).stdout
def next_(a, n):
    for _ in range(n): a.key("Right", wait=1.2); a.key("space", wait=1.2)
MORE = (552, 532)
def check_words():
    a = stories("words"); a.shot("folded", rest=False); a.click(*MORE, wait=2); a.shot("open", rest=False)
    a.click(355, 500, wait=1); a.shot("hidden-1s", rest=False); time.sleep(4); a.shot("hidden-5s", rest=False)
    a.click(500, 540, wait=2); a.shot("folded-again", rest=False); a.click(*MORE, wait=2); a.shot("open-again", rest=False); a.end()
def check_link():
    a = stories("link"); a.click(*MORE, wait=2); a.click(381, 467, wait=3); a.shot("clicked", rest=False); a.end()
def check_others():
    a = stories("others"); next_(a, 1); a.click(346, 532, wait=2); a.shot("arabic-open", rest=False)
    next_(a, 1); a.shot("quote-folded", rest=False); a.click(*MORE, wait=2); a.shot("quote-open", rest=False); a.end()
def check_code():
    a = stories("code"); next_(a, 3); a.shot("folded", rest=False)
    a.click(345, 493, wait=1.5); a.shot("header-clicked", rest=False); print("SAY folded header ->", repr(clip()), flush=True)
    a.click(330, 527, wait=2); a.shot("text-clicked", rest=False); a.end()
def check():
    for f in (check_words, check_link, check_others, check_code): f()

def scoutgallery():
    a = App("gallery"); a.click(150, 265, wait=3); a.shot("chat", rest=False)
    for y in (12, 12, 12): a.wheel(600, 300, -y); a.shot("up", rest=False)
    a.end()

def video():
    sh("ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=size=640x360:rate=25:duration=60", "-f", "lavfi", "-i", "sine=frequency=300:duration=60", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-movflags", "+faststart", SAMPLE + "/video.mp4")
    print("SAY video", os.path.getsize(SAMPLE + "/video.mp4"), flush=True)
    a = App("video"); a.click(150, 246, wait=4); a.wheel(600, 300, -40); a.wheel(600, 300, 3); a.shot("message", rest=False)
    a.click(480, 300, wait=5); a.shot("opened", rest=False)
    a.key("f", wait=3); full(a, "full"); a.key("f", wait=3); full(a, "back"); a.key("Escape", wait=2); full(a, "closed"); a.end()
def full(a, label):
    a.n += 1; sh("import", "-window", "root", SHOTS / f"{a.name}-{a.n:02d}-{label}.png"); print("SEE", label, "alive" if a.p.poll() is None else "GONE", flush=True)
    print("SAY", sh("xdotool", "search", "--onlyvisible", "--name", ".").split(), [sh("xdotool", "getwindowgeometry", w).replace("\n", " ") for w in sh("xdotool", "search", "--onlyvisible", "--name", ".").split()], flush=True)

def questions():
    b = App("questions", TG_SAMPLE_QUESTION="1"); time.sleep(12)
    for label in ("location", "download", "contact"): b.shot(label, rest=False); b.key("Return", wait=3)
    b.end()

def links():
    bin = pathlib.Path(tempfile.mkdtemp()); opened = bin / "opened"
    for tool in ("xdg-open", "gio"): (bin / tool).write_text(f'#!/bin/sh\necho "{tool} $@" >> {opened}\n'); (bin / tool).chmod(0o755)
    os.environ["PATH"] = f"{bin}:{os.environ['PATH']}"
    def say(label): print("SAY", label, opened.read_text() if opened.exists() else "nothing opened", flush=True); opened.unlink(missing_ok=True)
    a = App("links")
    a.click(150, 405, wait=3); a.click(500, 32, wait=3); a.click(672, 503, wait=4); a.shot("terms", rest=False); say("terms")
    a.key("Escape", wait=2); a.key("Escape", wait=2)
    a.click(150, 475, wait=3); a.click(500, 32, wait=3); a.click(672, 503, wait=4); a.shot("publish", rest=False); say("publish")
    a.key("Escape", wait=2); a.key("Escape", wait=2)
    a.click(150, 475, wait=3); a.click(500, 32, wait=3); a.click(865, 32, wait=3); a.click(388, 474, wait=1); a.shot("botfather", rest=False); time.sleep(5); a.shot("botfather-later", rest=False); say("botfather")
    a.end()

def chatlinks():
    for label, x, y in (("join-scheduled", 639, 139), ("author", 537, 109), ("giveaway", 497, 458)):
        a = App(label); a.click(150, 195, wait=4); a.wheel(600, 300, 60); a.click(x, y, wait=.5)
        for t in range(4): a.shot(str(t), rest=False); time.sleep(1.2)
        a.end()

def markdown():
    a = App("markdown"); a.shot("list", rest=False)
    a.click(150, 195, wait=3); a.wheel(600, 300, 60); a.shot("group", rest=False); a.wheel(600, 300, -4); a.shot("group-up", rest=False)
    a.click(500, 32, wait=3); a.shot("group-info", rest=False); a.click(865, 32, wait=3); a.shot("group-edit", rest=False); a.wheel(600, 400, 40); a.shot("group-edit-end", rest=False)
    a.key("Escape", wait=2); a.key("Escape", wait=2)
    for name, y in (("helper", 405), ("mybot", 475)):
        a.click(150, y, wait=3); a.click(500, 32, wait=3); a.shot(name + "-info", rest=False)
        if name == "mybot": a.click(865, 32, wait=3); a.shot("mybot-edit", rest=False); a.wheel(600, 400, 40); a.shot("mybot-edit-end", rest=False)
        a.key("Escape", wait=2); a.key("Escape", wait=2)
    a.click(56, 600, wait=3); a.shot("contacts", rest=False); a.click(150, 175, wait=12); a.shot("contact-chat", rest=False)
    a.click(500, 32, wait=3); a.shot("contact-info", rest=False); a.click(865, 32, wait=3); a.shot("contact-edit", rest=False); a.wheel(600, 400, 40); a.shot("contact-edit-end", rest=False)
    a.end()

def payments():
    a = App("payments"); a.shot("list", rest=False); a.click(150, 265, wait=3); a.shot("chat", rest=False); a.wheel(600, 300, 90)
    for i in range(14): a.shot(f"page{i:02d}", rest=False); a.wheel(600, 300, -4)
    a.end()
    for label, up, x, y in (("refunded", 400, 553, 201), ("refund-to", 400, 680, 261), ("receipt", 400, 480, 109), ("gift-link", 0, 600, 307), ("gift-view", 4, 600, 524)):
        a = App(label); a.click(150, 265, wait=3); a.wheel(600, 300, 90)
        if up: a.wheel(600, 300, -up)
        a.click(x, y, wait=2)
        for t in range(2): a.shot(str(t), rest=False); time.sleep(1.2)
        a.end()

def service():
    a = App("service"); a.shot("list", rest=False); a.click(150, 195, wait=3); a.wheel(600, 300, 60)
    for i in range(6): a.shot(f"page{i}", rest=False); a.wheel(600, 300, -4)
    a.end()
    for label, x, y in (("author", 553, 264), ("pinned", 632, 264), ("near", 703, 204), ("created", 650, 444)):
        a = App(label); a.click(150, 195, wait=3); a.wheel(600, 300, 60); a.click(x, y, wait=2)
        for t in range(2): a.shot(str(t), rest=False); time.sleep(1.2)
        a.end()

subprocess.Popen(["openbox"]); time.sleep(1)
def tips():
    a = App("tips"); a.shot("start", rest=False)
    for i in range(6): a.click(714, 481, wait=2); a.shot(f"next{i}", rest=False)
    for i in range(3): a.click(497, 481, wait=2); a.shot(f"previous{i}", rest=False)
    a.click(865, 32, wait=2); a.shot("closed", rest=False); a.click(865, 32, wait=2); a.shot("opened", rest=False)
    a.end()

def starts():
    link = pathlib.Path.home() / "work-app"
    def begin(part, sample, label):
        link.unlink(missing_ok=True); link.symlink_to(pathlib.Path.home() / f"work-{part}")
        if label == "cold": sh("sudo", "sh", "-c", "sync; echo 3 > /proc/sys/vm/drop_caches"); time.sleep(2)
        t = time.time(); p = subprocess.Popen([HOST / ".build/debug/Telegram", "--sample", sample], cwd=HOST, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        seen = None
        while time.time() - t < 90 and p.poll() is None:
            n = sh("bash", "-c", "import -window root -crop 60x260+260+220 +repage -depth 8 -format '%[fx:standard_deviation]' info: 2>/dev/null")
            if n and float(n) > 0.08: seen = time.time() - t; break
            time.sleep(.05)
        print("START", part, label, "none" if seen is None else f"{seen:.2f}", p.poll(), flush=True)
        if label == "cold": sh("import", "-window", "root", SHOTS / f"starts-{part}-{os.path.basename(sample)}.png")
        time.sleep(3); p.terminate(); p.wait(20); time.sleep(1)
    for i in range(8):
        for part in (("before", "after"), ("after", "before"))[i % 2]:
            sample = tempfile.mkdtemp(); begin(part, sample, "cold"); begin(part, tempfile.mkdtemp(), "fresh"); begin(part, sample, "again")

def tile():
    lavfi = lambda src, *a: sh("ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", src, *a)
    lavfi("testsrc2=size=1280x960", "-frames:v", 1, SAMPLE + "/photo.jpg"); lavfi("mandelbrot=size=1280x960", "-frames:v", 1, SAMPLE + "/photo.png")
    lavfi("testsrc=size=640x360:rate=25:duration=3", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart", SAMPLE + "/video.mp4")
    lavfi("smptebars=size=400x400:rate=25:duration=2", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart", SAMPLE + "/animation.mp4")
    print("SAY sample", {f: os.path.getsize(SAMPLE + "/" + f) for f in sorted(os.listdir(SAMPLE))}, flush=True)
    a = App("tile"); a.click(150, 265, wait=4); a.shot("chat", rest=False); a.click(440, 32, wait=4); a.shot("profile", rest=False)
    a.wheel(590, 400, 12); a.shot("media", rest=False); time.sleep(6)
    for x in range(400, 800, 40): sh("xdotool", "mousemove", a.x + x, a.y + 300); time.sleep(.1)
    time.sleep(1); a.shot("media-later", rest=False); a.wheel(590, 400, 40); a.shot("end", rest=False)
    a.end()

def tabs():
    lavfi = lambda src, *a: sh("ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", src, *a)
    lavfi("testsrc2=size=1280x960", "-frames:v", 1, SAMPLE + "/photo.jpg"); lavfi("mandelbrot=size=1280x960", "-frames:v", 1, SAMPLE + "/photo.png")
    a = App("tabs"); a.click(150, 265, wait=4); a.click(440, 32, wait=4); a.wheel(590, 400, 12); a.shot("media", rest=False)
    for name, x in (("files", 570), ("music", 636), ("gifs", 702), ("media2", 502)): a.click(x, 95, wait=3); a.shot(name, rest=False)
    a.end()

def still():
    os.environ["LOOK_WAIT"] = "3"
    for n in range(3):
        a = App(f"still{n}"); a.shot("3s", rest=False); time.sleep(7); a.shot("10s", rest=False); time.sleep(20); a.shot("30s", rest=False); a.end()

globals()[sys.argv[1]]()
