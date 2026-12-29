W = '.frame(width: 160, height: 100).background("#242424")'
BOX = 'Rect().fill("#cc6633").frame(width: 44, height: 36)'
STILL = 'Rect().fill("#33cc66").frame(width: 20, height: 20)'
go, move = ({"handle": {"name": n, "args": []}} for n in ("go", "move"))
GLIDE = [go, {"advance": 600}, move, {"advance": 100}, go, {"advance": 90}, {"advance": 60}, {"advance": 700}]
BACK = [go, {"advance": 600}, move, {"advance": 600}, move, {"advance": 100}, go, {"advance": 90}, {"advance": 60}, {"advance": 700}]
FAR = "state far = false\non move() { far = !far }\n"
A = '.animation(0.5)'
def on(view, t="|fade/0.4", steps=GLIDE): return (FAR + f'ZStack {{ if on {{ {view}.transition("{t}").animation(0.4) }} {STILL}.offset(x: 60, y: 30) }}{W}\n', steps)
P = {}
R = '.cornerRadius(10)'
BO, CO, BL = '.border("#ffffff", far ? 6 : 1)', '.border(far ? "#ffffff" : "#3366cc", 3)', '.blur(far ? 6 : 1)'
HOW = {"border": BO, "border thinner": '.border("#ffffff", far ? 1 : 8)', "border colour": CO, "border from nothing": '.border("#ffffff", far ? 6 : 0)', "border both": '.border(far ? "#ffffff" : "#3366cc", far ? 6 : 2)',
 "round border": R + BO, "round border colour": R + CO, "border and radius": '.cornerRadius(far ? 16 : 2)' + BO, "border and offset": BO + '.offset(y: far ? 14 : 0)', "border and scale": BO + '.scale(far ? 0.6 : 1)', "border and turn": BO + '.rotation(far ? 40 : 10)', "see-through border": '.border("#ffffff80", far ? 6 : 1)',
 "blur": BL, "blur from nothing": '.blur(far ? 6 : 0)', "blur to nothing": '.blur(far ? 0 : 6)', "round blur": R + BL, "blur and offset": BL + '.offset(y: far ? 14 : 0)', "blur and scale": BL + '.scale(far ? 0.6 : 1)', "blur and opacity": BL + '.opacity(far ? 0.4 : 1)'}
for n, m in HOW.items():
    b = BOX + m + A
    P[f"{n} of the view itself"] = on(b)
    P[f"{n} of a part"] = on(f'HStack(spacing: 6) {{ {b} {STILL} }}')
WHAT = {"text": 'Text("Ab12").font(size: 15).color("#ffffff")', "group": f'VStack(spacing: 2) {{ {STILL} {BOX} }}', "circle": 'Circle().fill("#cc33cc").frame(width: 32, height: 32)', "gradient": 'Rect().gradient(colors: ["#ff0000", "#0000ff"], angle: 90).frame(width: 44, height: 36)', "clip": f'ZStack {{ {BOX} }}.frame(width: 40, height: 40).background("#336699").cornerRadius(12).clip()', "card": f'ZStack {{ {STILL} }}.frame(width: 50, height: 40).background("#336699")', "path": 'Path("M2 2 L30 6 L16 28 Z").fill("#cc33cc").frame(width: 32, height: 32)'}
for n, v in WHAT.items():
    P[f"{n} with a border"] = on(f'HStack(spacing: 6) {{ {v}{BO}{A} {STILL} }}'); P[f"{n} with a blur"] = on(f'HStack(spacing: 6) {{ {v}{BL}{A} {STILL} }}')
    P[f"{n} with a border colour"] = on(f'HStack(spacing: 6) {{ {v}{CO}{A} {STILL} }}')
for t in ("|shrink", "|slideLeft/0.4", "|blur/0.4"):
    P["border in a view with " + t] = on(f'HStack(spacing: 6) {{ {BOX}{BO}{A} {STILL} }}', t); P["blur in a view with " + t] = on(f'HStack(spacing: 6) {{ {BOX}{BL}{A} {STILL} }}', t)
P["border back"] = on(f'HStack(spacing: 6) {{ {BOX}{BO}{A} {STILL} }}', steps=BACK); P["blur back"] = on(f'HStack(spacing: 6) {{ {BOX}{BL}{A} {STILL} }}', steps=BACK)
P["border over a round clip"] = on(f'ZStack {{ {BOX}{BO}{A} }}.frame(width: 50, height: 42).background("#336699").cornerRadius(12).clip()')
PAGES = P
D = '.border("#ffffff", width: far ? 6 : 2, dash: [6, 3])'
P["dashed border of a part"] = on(f'HStack(spacing: 6) {{ {BOX}{D}{A} {STILL} }}')
P["border between pixels"] = on(f'HStack(spacing: 6) {{ {BOX.replace("44", "43.5").replace("36", "35.5")}{BO}{A} {STILL} }}')

def turned(shape, how, t="|fade/0.4"): return on(f'HStack(spacing: 30) {{ {shape}{how}.rotation(30){A} {STILL} }}', t)
P["turned box with a still border grows"] = turned('Rect().fill("#cc6633").frame(width: far ? 70 : 44, height: 36)', '.border("#ffffff", 3)')
P["turned circle with a border"] = turned('Rect().fill("#cc6633").frame(width: 40, height: 40).cornerRadius(20)', '.border("#ffffff", far ? 8 : 2)')
P["turned high capsule with a border"] = turned('Rect().fill("#cc6633").frame(width: 20, height: 60).cornerRadius(10)', '.border("#ffffff", far ? 8 : 2)')
P["turned border to nothing in a blur"] = turned(BOX, '.border("#ffffff", far ? 0 : 6)', "|blur/0.4")
P["border to nothing"] = on(f'HStack(spacing: 6) {{ {BOX}.border("#ffffff", far ? 0 : 6){A} {STILL} }}')
P["border and size"] = on(f'HStack(spacing: 6) {{ Rect().fill("#cc6633").frame(width: far ? 70 : 44, height: 36).border("#ffffff", far ? 6 : 1){A} {STILL} }}')

P["border of dashes with a phase"] = on(f'HStack(spacing: 6) {{ {BOX}.border("#ffffff", far ? 8 : 2).dash(["pattern": [6, 4], "phase": 2]){A} {STILL} }}')
P["border of dashes"] = on(f'HStack(spacing: 6) {{ {BOX}.border("#ffffff", far ? 8 : 2).dash([6, 4]){A} {STILL} }}')

P["two parts with a blur, one in the other"] = on(f'ZStack {{ VStack(spacing: 2) {{ {STILL} {BOX}{BL}{A} }}{BL}{A} }}')
P["blur inside a round clip"] = on(f'ZStack {{ {BOX}{BL}{A} }}.frame(width: 50, height: 42).background("#336699").cornerRadius(12).clip()')
P["blur of a wide part at the edge"] = on(f'HStack(spacing: 0) {{ Rect().fill("#cc6633").frame(width: 150, height: 36){BL}{A} }}')
P["still blur of a part that moves"] = on(f'HStack(spacing: 6) {{ {BOX}.blur(4).offset(y: far ? 14 : 0){A} {STILL} }}')
P["still blur of a part that scales"] = on(f'HStack(spacing: 6) {{ {BOX}.blur(4).scale(far ? 0.5 : 1){A} {STILL} }}')
P["blur by keyframes"] = on(f'HStack(spacing: 6) {{ {BOX}.keyframes(blur: [0, 8], duration: 1) {STILL} }}')
P["blur thinner over a gradient"] = on(f'HStack(spacing: 6) {{ Rect().gradient(colors: ["#ff0000", "#0000ff"], angle: 90).frame(width: 44, height: 36).blur(far ? 1 : 7){A} {STILL} }}')
def part(v): return on(f'HStack(spacing: 6) {{ {v} {STILL} }}')
P["round card with a blur"] = part(f'ZStack {{ {BOX} }}.frame(width: 50, height: 42).background("#336699").cornerRadius(12).clip(){BL}{A}')
P["last child see-through in a blur"] = part(f'VStack(spacing: 2) {{ {STILL} {BOX}.opacity(0.5) }}{BL}{A}')
P["blur of a child in a still blur"] = part(f'VStack(spacing: 2) {{ {STILL} {BOX}{BL}{A} }}.blur(3)')
P["child moves in a still blur"] = part(f'ZStack {{ {BOX}.offset(x: far ? 20 : 0){A} }}.blur(4)')
P["still blur moves under a round clip"] = part(f'ZStack {{ {BOX}.blur(4).offset(x: far ? 20 : 0){A} }}.frame(width: 60, height: 42).background("#336699").cornerRadius(12).clip()')
P["blur in a straight clip"] = part(f'ZStack {{ {BOX}{BL}{A} }}.frame(width: 50, height: 42).clip()')
P["child moves in a moving blur"] = part(f'ZStack {{ {BOX}.offset(x: far ? 20 : 0){A} }}{BL}{A}')

P = {}
CARD = '.frame(width: 60, height: 42).background("#336699").cornerRadius(16).clip()'
THINGS = {"box": BOX, "round box": BOX + '.cornerRadius(10)', "circle": 'Circle().fill("#cc33cc").frame(width: 40, height: 40)', "gradient": 'Rect().gradient(colors: ["#ff0000", "#0000ff"], angle: 90).frame(width: 44, height: 36)', "text": 'Text("Ab12Wg").font(size: 26).color("#ffffff")', "path": 'Path("M2 2 L30 6 L16 28 Z").fill("#cc33cc").frame(width: 32, height: 32)', "blur": BOX + '.blur(4)', "shadow": BOX + '.shadow(color: "#000000", radius: 6, y: 3)', "border": BOX + '.border("#ffffff", 3)', "card": f'ZStack {{ {STILL} }}.frame(width: 50, height: 40).background("#cc6633").cornerRadius(8).clip()', "see-through": BOX + '.opacity(0.5)', "group": f'HStack(spacing: 2) {{ {STILL} {BOX} }}'}
MOVES = {"moves": '.offset(x: far ? 24 : 0, y: far ? 10 : 0)', "scales": '.scale(far ? 1.8 : 0.8)', "turns": '.rotation(far ? 50 : 0)', "blurs": '.blur(far ? 6 : 1)'}
for n, v in THINGS.items():
    for m, how in MOVES.items():
        P[f"{n} {m} under a round clip"] = part(f'ZStack {{ {v}{how}{A} }}{CARD}')
for t in ("|shrink", "|slideLeft/0.4", "|blur/0.4"): P["box moves under a round clip in " + t] = on(f'HStack(spacing: 6) {{ ZStack {{ {BOX}{MOVES["moves"]}{A} }}{CARD} {STILL} }}', t)
P["round clip moves over a still box"] = part(f'ZStack {{ {BOX} }}{CARD}.offset(x: far ? 20 : 0){A}')
P["round clip changes its radius"] = part(f'ZStack {{ {BOX} }}.frame(width: 60, height: 42).background("#336699").cornerRadius(far ? 20 : 4).clip(){A}')
P["round clip changes its size"] = part(f'ZStack {{ {BOX} }}.frame(width: far ? 40 : 70, height: 42).background("#336699").cornerRadius(16).clip(){A}')
PAGES = P
MV = '.offset(x: far ? 24 : 0, y: far ? 10 : 0)'
SHADE = 'Rect().gradient(colors: ["#ffffff80", "#ffffff00"], angle: 90)'
P["see-through tile with a sheen under a round clip"] = part(f'ZStack {{ ZStack {{ Rect().fill("#cc3333") {SHADE} }}.frame(width: 40, height: 32).opacity(0.8){MV}{A} }}{CARD}')
P["tile over a straight side in a shrinking card"] = on(f'HStack(spacing: 6) {{ ZStack(alignment: .topLeading) {{ Rect().fill("#cc6633").frame(width: 30, height: 14).offset(x: -8, y: far ? 14 : -6){A} }}.frame(width: 60, height: 42).background("#336699").cornerRadius(12).clip() {STILL} }}', "|shrink")
P["tile grows in a card scaled by keyframes"] = part(f'ZStack(alignment: .topLeading) {{ Rect().fill("#cc6633").frame(width: far ? 50 : 20, height: 20){A} }}{CARD}.keyframes(scale: [1, 0.8], duration: 1)')
P["tile leaves the corner"] = part(f'ZStack(alignment: .topLeading) {{ Rect().fill("#cc6633").frame(width: 30, height: 24).offset(x: far ? 20 : 0, y: far ? 10 : 0){A} }}{CARD}')
P["gradient leaves the corner"] = part(f'ZStack(alignment: .topLeading) {{ Rect().gradient(colors: ["#ff0000", "#0000ff"], angle: 45).frame(width: 30, height: 24).offset(x: far ? 20 : 0, y: far ? 10 : 0){A} }}{CARD}')
P["bordered tile leaves the corner"] = part(f'ZStack(alignment: .topLeading) {{ Rect().fill("#cc6633").frame(width: 30, height: 24).cornerRadius(6).border("#ffffff", 2).offset(x: far ? 20 : 0, y: far ? 10 : 0){A} }}{CARD}')
P["round clip in a round clip"] = part(f'ZStack {{ ZStack {{ {BOX}{MV}{A} }}.frame(width: 50, height: 36).background("#339966").cornerRadius(14).clip().offset(x: far ? 12 : 0){A} }}{CARD}')

P["see-through group moves in a shrinking view"] = on(f'HStack(spacing: 6) {{ ZStack {{ ZStack {{ {BOX} {STILL} }}.opacity(0.8){MV}{A} }}{CARD} {STILL} }}', "|shrink")
GROUP = f'ZStack {{ {BOX} {STILL} }}.opacity(0.8)'
P["see-through group moves under a round clip"] = part(f'ZStack {{ {GROUP}{MV}{A} }}{CARD}')
P["see-through group leaves a corner"] = part(f'ZStack(alignment: .topLeading) {{ {GROUP}{MV}{A} }}{CARD}')
P["see-through group moves with its round card"] = part(f'ZStack {{ {GROUP}{MV}{A} }}{CARD}.offset(y: far ? 14 : 0){A}')
P["see-through group scales under a round clip"] = part(f'ZStack {{ {GROUP}.scale(far ? 1.8 : 0.8){A} }}{CARD}')
SHINE = '.gradient(colors: ["#336699", "#993366"], angle: 90)'
P["see-through group moves over a gradient"] = part(f'ZStack {{ Rect(){SHINE} {GROUP}{MV}{A} }}.frame(width: 60, height: 42)')
P["see-through group moves in a straight clip over a gradient"] = part(f'ZStack {{ Rect(){SHINE} {GROUP}{MV}{A} }}.frame(width: 60, height: 42).clip()')
PAGES = P
P["group moves in a straight clip in a round card"] = part(f'ZStack(alignment: .topLeading) {{ ZStack(alignment: .topLeading) {{ {GROUP}{MV}{A} }}.frame(width: 50, height: 36).clip() }}{CARD}')
P["group moves in a straight clip in a round card that shrinks"] = on(f'HStack(spacing: 6) {{ ZStack(alignment: .topLeading) {{ ZStack(alignment: .topLeading) {{ {GROUP}{MV}{A} }}.frame(width: 50, height: 36).clip() }}{CARD} {STILL} }}', "|shrink")
P["still group in a round card that shrinks"] = on(f'HStack(spacing: 6) {{ ZStack {{ {GROUP} {BOX}{MV}{A} }}{CARD} {STILL} }}', "|shrink")
P["part of a still see-through group moves under a round clip"] = part(f'ZStack {{ ZStack {{ {STILL} {BOX}{MV}{A} }}.opacity(0.8) }}{CARD}')
PLATE = 'ZStack { Path("M0 0 L40 0 L40 30 L0 30 Z").fill("#cc6633") Rect().fill("#33cc66").frame(width: 10, height: 10) }.frame(width: 40, height: 30).cornerRadius(12).clip()'
for n, m in {"left": '.offset(x: far ? -24 : 0)', "up": '.offset(y: far ? -18 : 0)', "right and down": '.offset(x: far ? 24 : 0, y: far ? 18 : 0)'}.items():
    P[f"masked tile goes {n} under a round clip"] = part(f'ZStack {{ {PLATE}{m}{A} }}{CARD}')
    P[f"see-through group goes {n} under a round clip"] = part(f'ZStack {{ {GROUP}{m}{A} }}{CARD}')
PAGES = P
BIG = 'ZStack { Path("M0 0 L64 0 L64 80 L0 80 Z").fill("#cc6633") }.frame(width: 64, height: 80).cornerRadius(6).clip()'
P["row of masked tiles moves in a round card"] = part(f'ZStack(alignment: .topLeading) {{ HStack(spacing: 4) {{ {BIG} {BIG} }}.offset(x: far ? -30 : 0){A} }}.frame(width: 120, height: 90).background("#336699").cornerRadius(10).clip()')
P["see-through tiles move in a round card"] = part(f'ZStack(alignment: .topLeading) {{ HStack(spacing: 4) {{ {GROUP} {GROUP} }}.offset(x: far ? -30 : 0){A} }}.frame(width: 120, height: 90).background("#336699").cornerRadius(10).clip()')
PAGES = P
PATH = 'ZStack { Path("M0 0 L40 0 L40 30 L0 30 Z").fill("#cc6633") }.frame(width: 40, height: 30)'
MASKED = {"path": PATH + '.cornerRadius(12).clip()', "path in a see-through tile": PATH + '.cornerRadius(12).clip().opacity(0.5)', "text": 'ZStack { Text("Wg12Wg").font(size: 26).color("#ffffff") }.frame(width: 40, height: 30).background("#cc6633").cornerRadius(12).clip()', "picture of parts": 'VStack(spacing: 0) { ' + PATH + ' ' + PATH + ' }.frame(width: 40, height: 60).cornerRadius(12).clip()', "smooth path": PATH + '.cornerRadius(12, curve: .continuous).clip()', "blur": 'ZStack { ' + BOX + '.blur(4) }.frame(width: 40, height: 30).cornerRadius(12).clip()'}
HOW2 = {"moves": '.offset(x: far ? 24 : 0, y: far ? -8 : 6)', "scales": '.scale(far ? 0.6 : 1.2)', "turns": '.rotation(far ? 40 : 0)', "moves by its layout": '.padding(far ? 10 : 0)'}
M = {}
for n, v in MASKED.items():
    for h, m in HOW2.items():
        M[f"{n} with corners {h}"] = part(f'{v}{m}{A}')
for t in ("|shrink", "|slideLeft/0.4", "|blur/0.4"): M["path with corners moves in " + t] = on(f'HStack(spacing: 6) {{ {MASKED["path"]}{HOW2["moves"]}{A} {STILL} }}', t)
M["two paths with corners, one moves"] = part(f'HStack(spacing: 4) {{ {MASKED["path"]}{HOW2["moves"]}{A} {MASKED["path"]} }}')
M["path with corners moves with its row"] = part(f'HStack(spacing: 4) {{ {MASKED["path"]} {STILL} }}{HOW2["moves"]}{A}')
M["path with corners in a card with corners"] = part(f'ZStack {{ {MASKED["path"]}{HOW2["moves"]}{A} }}.frame(width: 60, height: 42).background("#336699").cornerRadius(16).clip()')
M["masked path moves"] = part(f'{PATH}.mask {{ Circle().fill("#000000").frame(width: 28, height: 28) }}{HOW2["moves"]}{A}')
M["row of masked tiles moves"] = P["row of masked tiles moves in a round card"]
for n in ("left", "up", "right and down"): M[f"masked tile goes {n}"] = P[f"masked tile goes {n} under a round clip"]
M["path with corners grows"] = part('ZStack { Path("M0 0 L40 0 L40 30 L0 30 Z").fill("#cc6633") }.frame(width: far ? 60 : 40, height: 30).background("#336699").cornerRadius(12).clip()' + A)
M["path with corners changes its radius"] = part(PATH + '.cornerRadius(far ? 15 : 3).clip()' + A)
def tile(w, h, r=12): return f'ZStack(alignment: .topLeading) {{ Path("M0 0 L60 0 L60 40 L0 40 Z").fill("#cc6633").frame(width: 60, height: 40) }}.frame(width: {w}, height: {h}, alignment: .topLeading).background("#336699").cornerRadius({r}).clip()'
M["masked tile grows wide"] = part(tile("far ? 90 : 50", 36) + A)
M["masked tile grows high"] = part(tile(50, "far ? 80 : 36") + A)
M["masked tile grows both ways"] = part(tile("far ? 90 : 50", "far ? 80 : 36") + A)
M["masked tile shrinks"] = part(tile("far ? 40 : 90", "far ? 30 : 80") + A)
M["large masked tile grows"] = part(tile("far ? 120 : 80", "far ? 96 : 80", 4) + A)
M["large masked tile moves"] = part(tile(100, 90, 4) + '.offset(x: far ? -16 : 0)' + A)
PAGE = 'ZStack(alignment: .topLeading) { Path("M0 0 L90 0 L90 40 L0 40 Z").fill("#cc6633").frame(width: 90, height: 40) }.frame(width: 90, height: 40).cornerRadius(14).clip()'
M["page of the frame of its card"] = part(f'ZStack(alignment: .topLeading) {{ {PAGE}.offset(x: far ? -60 : 0){A} }}.frame(width: 90, height: 40).background("#336699").cornerRadius(14).clip()')
M["page moves in a card that was masked"] = part(f'ZStack(alignment: .topLeading) {{ {PATH}{MV}{A} }}.frame(width: 60, height: 42).background("#336699").cornerRadius(16).clip()')
M["masked tile turns next to a turning path"] = part(f'HStack(spacing: 4) {{ {PATH}.cornerRadius(12).clip().rotation(far ? 40 : 0){A} Path("M0 0 L20 10 L0 20 Z").fill("#33cc66").frame(width: 20, height: 20).rotation(far ? 90 : 0){A} }}')
M["blurred picture in a growing tile"] = part(f'ZStack {{ {BOX}.blur(4) }}.frame(width: far ? 80 : 50, height: 40).background("#336699")' + A)
for t in ("|shrink", "|slideLeft/0.4", "|slideUp/0.4"):
    M["tile moves in a card in " + t] = on(f'HStack(spacing: 6) {{ ZStack {{ {MASKED["path"]}{HOW2["moves"]}{A} }}{CARD} {STILL} }}', t)
    M["plain round tile moves in " + t] = on(f'HStack(spacing: 6) {{ ZStack {{ {BOX} }}.frame(width: 40, height: 30).cornerRadius(12).clip(){HOW2["moves"]}{A} {STILL} }}', t)
    M["round card moves with a moving box in " + t] = on(f'HStack(spacing: 6) {{ ZStack {{ {BOX}{MV}{A} }}{CARD}{HOW2["moves"]}{A} {STILL} }}', t)
PAGES = M
SOFT = {"box": BOX, "text": 'Text("Wg12Wg").font(size: 26).color("#ffffff")', "path": PATH, "group": f'HStack(spacing: 2) {{ {STILL} {BOX} }}', "round card": f'ZStack {{ {BOX} }}.frame(width: 50, height: 42).background("#336699").cornerRadius(12).clip()', "gradient": 'Rect().gradient(colors: ["#ff0000", "#0000ff"], angle: 90).frame(width: 44, height: 36)', "see-through": BOX + '.opacity(0.5)', "round card with a path": PATH + '.cornerRadius(12).clip()'}
HOW3 = {"moves": MV, "scales": '.scale(far ? 0.6 : 1.2)', "turns": '.rotation(far ? 40 : 0)', "moves by its layout": '.padding(far ? 10 : 0)', "moves and blurs more": '.offset(x: far ? 24 : 0)'}
B = {}
for n, v in SOFT.items():
    for h, m in HOW3.items(): B[f"blurred {n} {h}"] = part(f'{v}.blur({"far ? 6 : 2" if "more" in h else "4"}){m}{A}')
for h, m in HOW3.items():
    B[f"blurred box {h} under a round clip"] = part(f'ZStack {{ {BOX}.blur(4){m}{A} }}{CARD}')
    B[f"blurred box {h} under a straight clip"] = part(f'ZStack {{ {BOX}.blur(4){m}{A} }}.frame(width: 60, height: 42).background("#336699").clip()')
B["blurred box grows"] = part('Rect().fill("#cc6633").frame(width: far ? 70 : 40, height: 36).blur(4)' + A)
B["blurred row grows around a box"] = part(f'ZStack {{ {BOX} }}.frame(width: far ? 90 : 50, height: 40).background("#336699").blur(4)' + A)
B["part moves in a still blur"] = part(f'HStack(spacing: 4) {{ {STILL} {BOX}{MV}{A} }}.blur(4)')
B["part moves in a moving blur"] = part(f'HStack(spacing: 4) {{ {STILL} {BOX}.offset(y: far ? 10 : 0){A} }}.blur(4){MV}{A}')
B["blur leaves a clip"] = part(f'ZStack {{ {BOX}.blur(4).offset(x: far ? 90 : 0){A} }}{CARD}')
for t in ("|shrink", "|slideLeft/0.4", "|blur/0.4"): B["blurred box moves in " + t] = on(f'HStack(spacing: 6) {{ {BOX}.blur(4){MV}{A} {STILL} }}', t)
PAGES = B

ONE = 'ZStack { Rect().fill("#cc6633").frame(width: 44, height: 36) }.frame(width: 44, height: 36)'
O = {}
for h, m in HOW3.items(): 
    if h != "turns": O[f"one box in a blurred round card {h}"] = part(f'{ONE}.cornerRadius(12).clip().blur({"far ? 6 : 2" if "more" in h else "4"}){m}{A}')
O["one box moves in a still blur"] = part(f'ZStack {{ {BOX}{MV}{A} }}.frame(width: 60, height: 42).blur(4)')
O["one box scales in a still blur"] = part(f'ZStack {{ {BOX}.scale(far ? 0.5 : 1){A} }}.blur(4)')
O["one box moves in a still clip in a still blur"] = part(f'ZStack {{ {BOX}{MV}{A} }}.frame(width: 50, height: 40).clip().blur(3)')
O["blurred box with a shadow moves"] = part(f'{BOX}.blur(2).shadow(color: "#ffffff", radius: 6, y: 3){MV}{A}')
O["blurred row with a shadow moves"] = part(f'HStack(spacing: 2) {{ {STILL} {BOX} }}.blur(2).shadow(color: "#ffffff", radius: 6, y: 3){MV}{A}')
TILE = 'ZStack(alignment: .topLeading) { Rect().fill("#ffffff").frame(width: 20, height: 30) Rect().fill("#cc33cc").frame(width: 60, height: 30).offset(x: 20) }.frame(width: 50, height: 30, alignment: .topLeading).clip()'
O["clipped tile moves in a still blur"] = part(f'ZStack(alignment: .topLeading) {{ Rect().fill("#336699").frame(width: 90, height: 40) {TILE}.offset(x: far ? 30 : 0){A} }}.blur(2)')
WIDE = 'ZStack { Rect().fill("#ffffff").frame(width: 100, height: 30) Rect().fill("#cc33cc").frame(width: 20, height: 30) }.frame(width: 60, height: 30).clip()'
O["blurred clipped tile in the corner of a card"] = part(f'ZStack(alignment: .topLeading) {{ {WIDE}.blur(2).offset(x: far ? 30 : 0){A} }}.frame(width: 100, height: 50, alignment: .topLeading).background("#336699").clip()')
O["blurred clipped tile in the corner of a round card"] = part(f'ZStack(alignment: .topLeading) {{ {WIDE}.blur(2).offset(x: far ? 30 : 0){A} }}.frame(width: 100, height: 50, alignment: .topLeading).background("#336699").cornerRadius(12).clip()')
PAGES = O
O["one box moves in a shader"] = part(f'ZStack {{ {BOX}{MV}{A} }}.frame(width: 110, height: 42).shader("grayscale", 1)')
O["one box fades in a still blur"] = part(f'ZStack {{ {BOX}.opacity(far ? 0.3 : 1){A} }}.blur(4)')
O["path moves under a round clip in a still blur"] = part(f'ZStack(alignment: .topLeading) {{ {PATH}.offset(x: far ? 30 : 0){A} }}{CARD}.blur(3)')
O["path under a round clip in a blur moves"] = part(f'ZStack(alignment: .topLeading) {{ {PATH} }}{CARD}.blur(3){MV}{A}')
O["blurred see-through group moves in a clip"] = part(f'ZStack {{ ZStack {{ {BOX} {STILL} }}.opacity(0.5).blur(4){MV}{A} }}.frame(width: 60, height: 42).background("#336699").clip()')
O["see-through group with a moving box in a still blur"] = part(f'ZStack {{ ZStack {{ {STILL} {BOX}{MV}{A} }}.opacity(0.5) }}.frame(width: 110, height: 42).background("#336699").blur(2)')
EMPTY = 'ZStack { Rect().fill("#ffffff").frame(width: 30, height: 20).opacity(0) }.frame(width: 40, height: 30).cornerRadius(12).clip()'
WPATH = 'Path("M0 0 L60 0 L60 40 L0 40 Z").fill("#cc6633").frame(width: 60, height: 40)'
O["path moves beside an empty round tile in a blur"] = part(f'ZStack(alignment: .topLeading) {{ {EMPTY} {WPATH}.offset(x: far ? 30 : 0){A} }}.blur(3)')
O["blurred round tile at the edge moves out while its view slides in"] = on(f'HStack(spacing: 6) {{ {STILL} {MASKED["path"]}.blur(3).offset(x: far ? 60 : 20){A} }}', "|slideLeft/0.4")
PAGES = {**B, **O}
PAGES = dict(list(O.items())[-8:])

PAGES = dict(list(PAGES.items())[0::1])
