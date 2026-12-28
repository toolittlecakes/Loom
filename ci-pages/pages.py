W = '.frame(width: 160, height: 100).background("#242424")'
BOX = 'Rect().fill("#cc6633").frame(width: 44, height: 36)'
STILL = 'Rect().fill("#33cc66").frame(width: 20, height: 20)'
go, move = ({"handle": {"name": n, "args": []}} for n in ("go", "move"))
GLIDE = [go, {"advance": 600}, move, {"advance": 100}, go, {"advance": 90}, {"advance": 60}, {"advance": 700}]
BACK = [go, {"advance": 600}, move, {"advance": 600}, move, {"advance": 100}, go, {"advance": 90}, {"advance": 60}, {"advance": 700}]
FAR = "state far = false\non move() { far = !far }\n"
A = '.animation(0.5)'
def on(view, t="|fade/0.4", steps=GLIDE): return (FAR + f'ZStack {{ if on {{ {view}.transition("{t}").animation(0.4) }} {STILL}.offset(x: 60, y: 30) }}{W}\n', steps)
HOW = {"scale": ".scale(far ? 0.6 : 1)", "larger": ".scale(far ? 1.5 : 1)", "from small": ".scale(far ? 1.2 : 0.5)", "one axis": ".scale(x: far ? 0.5 : 1, y: 1)", "both axes": ".scale(x: far ? 0.5 : 1.2, y: far ? 1.3 : 0.8)",
 "turn": ".rotation(far ? 40 : 0)", "turn on": ".rotation(far ? 60 : 20)", "turn to rest": ".rotation(far ? 0 : 50)", "scale and turn": ".scale(far ? 0.6 : 1).rotation(far ? 40 : 10)",
 "scale and offset": ".scale(far ? 0.6 : 1).offset(y: far ? 14 : 0)", "turn and offset": ".rotation(far ? 40 : 5).offset(x: far ? 14 : 0)", "still scale with offset": ".scale(0.7).offset(y: far ? 14 : 0)", "still turn with offset": ".rotation(20).offset(y: far ? 14 : 0)",
 "scale by a corner": '.anchor(.topLeading).scale(far ? 0.6 : 1)', "turn by a corner": '.anchor(.topLeading).rotation(far ? 40 : 10)', "mirror": ".scale(x: far ? -1 : 1, y: 1)", "to nothing": ".scale(far ? 0 : 1)"}
P = {}
for n, m in HOW.items():
    b = BOX + m + A
    P[f"{n} of the view itself"] = on(b)
    P[f"{n} of a part"] = on(f'HStack(spacing: 6) {{ {b} {STILL} }}')
    P[f"{n} of a nested part"] = on(f'VStack {{ ZStack {{ {b} }}.frame(width: 100, height: 60).background("#336699") }}')
SC, TU = HOW["scale"] + A, HOW["turn on"] + A
WHAT = {"text": 'Text("Ab12").font(size: 15).color("#ffffff")', "group": f'VStack(spacing: 2) {{ {STILL} {BOX} }}', "group with text": 'HStack(spacing: 3) { Rect().fill("#cc6633").frame(width: 14, height: 14) Text("Ab").font(size: 14).color("#ffffff") }',
 "round box": BOX + '.cornerRadius(12)', "bordered box": BOX + '.cornerRadius(8).border("#ffffff", 3)', "shaded box": BOX + '.shadow(radius: 5, y: 2, color: "#ffffff")', "gradient": 'Rect().gradient(colors: ["#ff0000", "#0000ff"], angle: 90).frame(width: 44, height: 36)',
 "round clip": f'ZStack {{ {BOX} }}.frame(width: 40, height: 40).background("#336699").cornerRadius(12).clip()', "see-through group": f'ZStack {{ {BOX} {STILL} }}.opacity(0.5)', "see-through box": BOX + '.opacity(0.5)', "blurred box": BOX + '.blur(2)',
 "path": 'Path("M2 2 L30 6 L16 28 Z").fill("#cc33cc").frame(width: 32, height: 32)', "circle": 'Circle().fill("#cc33cc").frame(width: 32, height: 32)', "glass": 'Text("G").color("#ffffff").frame(width: 40, height: 30).glass()'}
for n, v in WHAT.items():
    P[f"{n} scales"] = on(f'HStack(spacing: 6) {{ {v}{SC} {STILL} }}')
    P[f"{n} turns"] = on(f'HStack(spacing: 6) {{ {v}{TU} {STILL} }}')
IN = lambda inner, outer: f'HStack(spacing: 6) {{ ZStack {{ {BOX}{inner} }}.frame(width: 60, height: 50).background("#336699"){outer} {STILL} }}'
for n, (i, o) in {"scale in a scale": (SC, SC), "turn in a scale": (TU, SC), "scale in a turn": (SC, TU), "turn in a turn": (TU, TU), "offset in a scale": (".offset(y: far ? 14 : 0)" + A, SC), "offset in a turn": (".offset(y: far ? 14 : 0)" + A, TU), "growth in a scale": ("", SC), "scale in a still scale": (SC, ".scale(0.8)"), "scale in a still turn": (SC, ".rotation(20)"), "turn in a still scale": (TU, ".scale(0.8)"), "scale in an offset": (SC, ".offset(y: far ? 14 : 0)" + A), "dimmed scale": (SC, ".opacity(far ? 0.3 : 1)" + A)}.items(): P[n] = on(IN(i, o))
P["growth in a scale"] = on(IN("", SC).replace("width: 44", "width: far ? 20 : 44").replace("height: 36)", "height: 36)" + A))
for t in ("|shrink", "|slideLeft/0.4", "|blur/0.4"):
    P["scale in a view with " + t] = on(f'HStack(spacing: 6) {{ {BOX}{SC} {STILL} }}', t); P["turn in a view with " + t] = on(f'HStack(spacing: 6) {{ {BOX}{TU} {STILL} }}', t)
for n, m in (("scale", SC), ("turn", TU)):
    P[n + " back"] = on(f'HStack(spacing: 6) {{ {BOX}{m} {STILL} }}', steps=BACK)
    P[n + " by a spring"] = on(f'HStack(spacing: 6) {{ {BOX}{m.replace(A, ".animation(spring: 0.5)")} {STILL} }}')
def layered(look, m): return f'HStack(spacing: 6) {{ HStack(spacing: 3) {{ {STILL} {STILL} Rect().fill("#cc6633").frame(width: 24, height: 24){m} }}{look} {STILL} Rect().fill("#cc33cc").frame(width: 12, height: 30) }}'
for n, look in {"turned": ".rotation(8)", "blurred": ".blur(2)", "faded": ".opacity(0.5)", "clipped": '.background("#336699").cornerRadius(10).clip()', "shadowed": '.shadow(radius: 4, y: 5, opacity: 0.6, path: false)'}.items():
    P[f"scale in a {n} group"] = on(layered(look, SC)); P[f"turn in a {n} group"] = on(layered(look, TU))
P["a row under a part that scales"] = on(f'VStack(spacing: 2) {{ {BOX}{SC} HStack(spacing: 4) {{ {STILL} {STILL} }} {STILL} }}')
ALL = dict(P); P = {}
ONE, SM, RO = ".scale(x: far ? 0.5 : 1.2, y: 1)" + A, ".scale(far ? 0.5 : 1)" + A, ".rotation(far ? 60 : 20)" + A
SMALL = 'Rect().fill("#cc6633").frame(width: 20, height: 16)'
CONIC = 'Rect().gradient(colors: ["#ff0000", "#0000ff", "#ff0000"], type: "conic").frame(width: 24, height: 24)'
for n, m in (("scale", SM), ("turn", RO)):
    P[f"copies {n}"] = on(f'ZStack {{ {SMALL}{m} }}.frame(width: 24, height: 24).replicate(count: 3, offset: 40)')
    P[f"turned copies {n}"] = on(f'ZStack {{ {SMALL}.offset(x: 22){m} }}.frame(width: 80, height: 80).replicate(count: 3, rotation: 90)')
    P[f"copies {n} as a whole"] = on(f'ZStack {{ {SMALL} }}.frame(width: 24, height: 24).replicate(count: 3, offset: 30){m}')
    P[f"part {n} in a moved matrix"] = on(f'ZStack {{ {SMALL}{m} }}.frame(width: 60, height: 50).background("#336699").transform([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 30, 10, 0, 1])')
    P[f"box and conic {n}"] = on(f'ZStack {{ {BOX} {CONIC} }}{m}')
    P[f"box and text {n} in a row"] = on(f'HStack(spacing: 4) {{ {SMALL} Text("Ab").font(size: 14).color("#ffffff") {CONIC} }}{m}')
P["box and conic on one axis"] = on(f'ZStack {{ {BOX} {CONIC} }}{ONE}')
P["box and emoji on one axis"] = on(f'ZStack {{ {BOX} Text("😀").font(size: 20) }}{ONE}')
P["growth with an own still scale"] = on(f'HStack(spacing: 6) {{ Rect().fill("#cc6633").frame(width: far ? 60 : 30, height: 36).scale(0.7){A} {STILL} }}')
P["scroll with a part that scales"] = on(f'Scroll {{ VStack(spacing: 4) {{ {BOX}{SM} {STILL} {STILL} {STILL} }} }}.frame(width: 80, height: 60)')
P["round box on one axis"] = on(f'ZStack {{ {BOX}.cornerRadius(10) {CONIC} }}{ONE}')
CARD = lambda inner, m=SM: on(f'ZStack {{ {inner} }}.frame(width: 90, height: 60).background("#336699"){m}')
P["scaling card with a turning conic"] = CARD(f'ZStack {{ {SMALL} {CONIC} }}{RO}')
P["scaling card with a turning conic and a turning box"] = CARD(f'HStack(spacing: 8) {{ ZStack {{ {SMALL} {CONIC} }}{RO} {SMALL}{RO} }}')
P["scaling card with a mirrored box"] = CARD(f'{BOX}.scale(x: far ? -1 : 1, y: 1){A}')
P["scaling card with a mirrored conic"] = CARD(f'{CONIC}.scale(x: far ? -1 : 1, y: 1){A}')
P["scaling round card with a turning conic"] = on(f'ZStack {{ ZStack {{ {BOX} {CONIC} }}{RO} }}.frame(width: 50, height: 50).background("#336699").cornerRadius(12).clip(){SM}')
PAGES = P

PAGES = {**ALL, **P}

PAGES = dict(list(PAGES.items())[3::4])
