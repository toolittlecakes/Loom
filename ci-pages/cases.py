import sys
from pathlib import Path
sys.path.insert(0, "rust/runtime-proof")
import check_pixel_exits as exits
swift, native = (Path(p).resolve() for p in sys.argv[1:3])
hud = lambda t: 'if !on { ZStack { Rect().fill("#cc0000").frame(width: 12, height: 12) }' + t + '.id("hud") }'
circle = 'ZStack(alignment: .topLeading) { Circle().border(ink, 1).frame(width: 10.5, height: 10.5).offset(x: 1, y: 1) }.frame(width: 12.5, height: 12.5).offset(x: 7, y: 11.5)'
icon = 'Image("").frame(width: 10, height: 6).offset(x: 8, y: 36).opacity(0.75).animation(duration: 0.2, curve: "easeOut")'
box = lambda inner, bg="none": 'ZStack(alignment: .topLeading) { ' + inner + ' }.frame(width: 26, height: 50).background(' + bg + ').cornerRadius(13).border(ink, 1)'
lock = lambda inner, t: 'if on { ZStack(alignment: .top) { ' + inner + ' }.frame(width: 26, height: 50)' + t + '.id("lock") }'
fade, only = '.transition("fade/0.2|fade/0.2")', '.transition("|fade/0.2")'
cases = {
    "whole": (hud(fade), lock(box(icon + "\n" + circle), only)),
    "no icon": (hud(fade), lock(box(circle), only)),
    "outline only": (hud(fade), lock(box('Spacer()'), only)),
    "hud goes at once": (hud('.transition("none")'), lock(box(icon + "\n" + circle), only)),
    "lock without transition": (hud(fade), lock(box(icon + "\n" + circle), "")),
    "with background": (hud(fade), lock(box(icon + "\n" + circle, '"#1c1c1e"'), only)),
    "no hud": ("", lock(box(icon + "\n" + circle), only)),
    "lock from the start": (hud(fade).replace("!on", "false"), lock(box(icon + "\n" + circle), only).replace("if on", "if true")),
}
for ink in ("none", '"#ffffff"'):
    for name, (a, b) in cases.items():
        body = f"meta structuralAnimation = 0\nstate on = false\nstate none = nil\nstate ink = {'nil' if ink == 'none' else ink}\non hide() {{ on = true }}\nZStack(alignment: .topLeading) {{\n{a}\n{b}\n}}.frame(width: 160, height: 80)\n"
        try:
            exits.replay_exit(swift, native, name, body)
            print("LOCK", ink, name, "equal", flush=True)
        except Exception as error:
            print("LOCK", ink, name, str(error)[:300], flush=True)
