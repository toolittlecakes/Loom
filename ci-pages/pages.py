W = '.frame(width: 160, height: 100).background("#242424")'
T = 'Text("Ab").font(size: 15).color("#ffffff")'
G = '.glassGroup(spacing: 24)'
def g(w=44, h=36, r=18, more="", inner="", tint=""): return f'ZStack {{ {inner} }}.frame(width: {w}, height: {h}).glass(radius: {r}{tint}){more}'
def on(view, t): return f'ZStack {{ Text("Background 0123").font(size: 18).color("#ff8800") if on {{ {view}.transition("{t}").animation(0.4) }} }}{W}\n'
PAIR = f'HStack(spacing: 6) {{ {g()} {g()} }}'
HOW = {"fades": "|fade/0.4", "moves": "|fade/0.4+x-20", "shrinks": "|shrink", "slides": "|slideLeft/0.4", "both ways": "fade/0.3+y8|fade/0.4+y-10"}
TINT = ', tint: "#33cc66", tintAlpha: 0.7'
P = {}
for n, t in HOW.items():
    P[f"pair {n}"] = on(PAIR + G, t)
    P[f"pair with text {n}"] = on(f'HStack(spacing: 6) {{ {g(inner=T)} {g(inner=T)} }}{G}', t)
    P[f"one panel in a group {n}"] = on(f'HStack(spacing: 6) {{ {g()} {T} }}{G}', t)
    P[f"group in a card {n}"] = on(f'ZStack {{ Rect().fill("#336699") {PAIR}{G} }}.frame(width: 120, height: 60)', t)
    P[f"tinted pair {n}"] = on(f'HStack(spacing: 6) {{ {g(tint=TINT)} {g()} }}{G}', t)
    P[f"unequal three {n}"] = on(f'HStack(spacing: 5) {{ {g(30, 24, 12)} {g(40, 40, 10)} {g(24, 24, 12)} }}{G}', t)
    P[f"apart pair {n}"] = on(f'HStack(spacing: 30) {{ {g(36)} {g(36)} }}.glassGroup(spacing: 6)', t)
F = "|fade/0.4"
P["see-through group"] = on(PAIR + G + '.opacity(0.5)', F)
P["two groups in a card"] = on(f'VStack(spacing: 6) {{ HStack(spacing: 6) {{ {g(40, 24, 12)} {g(40, 24, 12)} }}{G} HStack(spacing: 6) {{ {g(40, 24, 12)} {g(40, 24, 12)} }}{G} }}', F)
P["box in front of the first panel"] = on(f'HStack(spacing: 6) {{ Rect().fill("#cc6633").frame(width: 20, height: 20) {g()} {g()} }}{G}', F)
P["scaled group"] = on(PAIR + G + '.scale(0.8)', F)
P["scaled group shrinks"] = on(PAIR + G + '.scale(0.8)', "|shrink")
P["scaled panel in a group"] = on(f'HStack(spacing: 6) {{ {g(more=".scale(0.8)")} {g()} }}{G}', F)
def part(a, b, t=F): return f'ZStack {{ Text("Background 0123").font(size: 18).color("#ff8800") HStack(spacing: 6) {{ {a} {b} }}{G} }}{W}\n'
def leaves(v, t=F): return f'if on {{ {v}.transition("{t}").animation(0.4) }}'
P["first panel leaves"] = part(leaves(g()), g())
P["second panel leaves"] = part(g(), leaves(g()))
P["both panels leave"] = part(leaves(g()), leaves(g()))
P["second panel moves away"] = part(g(), leaves(g(), "|slideRight/0.4"))
P["group leaves and a panel goes further"] = on(f'HStack(spacing: 6) {{ {g()} {leaves(g(), "|fade/0.2+x20")} }}{G}', F)
P["group leaves and the first panel goes further"] = on(f'HStack(spacing: 6) {{ {leaves(g(), "|fade/0.2+x-20")} {g()} }}{G}', F)
P["panels change while the group leaves"] = on(f'HStack(spacing: 6) {{ {g()} ZStack {{}}.frame(width: on ? 44 : 20, height: 36).glass(radius: 18).animation(0.3) }}{G}', F)
P["stacked pair"] = on(f'VStack(spacing: 5) {{ {g(60, 26, 13)} {g(60, 26, 13)} }}{G}', F)
P["group blurs"] = on(PAIR + G, "|blur/0.4")
P["hex union"] = f'ZStack {{ if shown {{ HStack(spacing: 6) {{ {g(44, 64, 22)} {g(44, 64, 22)} }}{G}.transition("|fade/1/linear") }} }}.frame(width: 256, height: 128)\n'
R = '.frame(width: 130, height: 60).background("#336699").cornerRadius(20).clip()'
for n, t in HOW.items():
    P[f"pair in a round card {n}"] = on(f'ZStack {{ {PAIR}{G} }}{R}', t)
P["wide pair in a round card"] = on(f'ZStack {{ HStack(spacing: 6) {{ {g(62, 56, 16)} {g(62, 56, 16)} }}{G} }}{R}', F)
P["one panel in a round card"] = on(f'ZStack {{ {g(62, 56, 16)} }}{R}', F)
P["two groups in a round card"] = on(f'ZStack {{ VStack(spacing: 4) {{ HStack(spacing: 6) {{ {g(60, 26, 12)} {g(60, 26, 12)} }}{G} HStack(spacing: 6) {{ {g(40, 26, 12)} {g(40, 26, 12)} }}{G} }} }}{R}', F)
go, move = ({"handle": {"name": n, "args": []}} for n in ("go", "move"))
GLIDE = [go, {"advance": 600}, move, {"advance": 100}, go, {"advance": 90}, {"advance": 60}, {"advance": 700}]
FAR = "state far = false\non move() { far = !far }\n"
AWAY = '.offset(y: far ? 14 : 0).animation(0.5)'
P["the first panel glides while the group leaves"] = (FAR + on(f'HStack(spacing: 6) {{ {g(more=AWAY)} {g()} }}{G}', F), GLIDE)
P["the second panel glides while the group leaves"] = (FAR + on(f'HStack(spacing: 6) {{ {g()} {g(more=AWAY)} }}{G}', F), GLIDE)
P["the group glides while it leaves"] = (FAR + on(f'HStack(spacing: 6) {{ {g()} {g()} }}{G}{AWAY}', F), GLIDE)
P["a label between the panels fades on its own"] = on(f'HStack(spacing: 6) {{ {g()} {leaves(T, "|fade/0.15")} {g()} }}{G}', F)
P["a label before the panels fades on its own"] = on(f'HStack(spacing: 6) {{ {leaves(T, "|fade/0.15")} {g()} {g()} }}{G}', F)
P["hex round"] = f'ZStack {{ if shown {{ ZStack {{ HStack(spacing: 6) {{ {g(61, 64, 22)} {g(61, 64, 22)} }}{G} }}.frame(width: 128, height: 64).background("#336699").cornerRadius(20).clip().transition("|fade/1/linear") }} }}.frame(width: 256, height: 128)\n'
P["a label before the panels leaves, the group stays"] = part(leaves(T), g() + " " + g())
P["a label between the panels leaves, the group stays"] = part(g(), leaves(T) + " " + g())
P["a label shrinks before the panels, the group stays"] = part(leaves(T, "|shrink"), g() + " " + g())
BOX = 'Rect().fill("#cc6633").frame(width: 44, height: 36)'
Q = {}
for n, v, more in (("boxes", BOX, ""), ("texts", T, ""), ("lone glasses", g(), ""), ("joined glasses", g(), G)):
    row = lambda a, b, c="": f'ZStack {{ Text("Background 0123").font(size: 18).color("#ff8800") HStack(spacing: 6) {{ {a} {b} {c} }}{more} }}{W}\n'
    Q[f"{n}: the first leaves"] = row(leaves(v), v)
    Q[f"{n}: the second leaves"] = row(v, leaves(v))
    Q[f"{n}: both leave"] = row(leaves(v), leaves(v))
    Q[f"{n}: both leave by one if"] = f'ZStack {{ HStack(spacing: 6) {{ if on {{ {v}.transition("{F}").animation(0.4) {v}.transition("{F}").animation(0.4) }} }}{more} }}{W}\n'
    Q[f"{n}: two of three leave"] = row(leaves(v), leaves(v), v)
    Q[f"{n}: one leaves, two stay"] = row(leaves(v), v, v)
    Q[f"{n}: the middle one leaves"] = row(v, leaves(v), v)
PAGES = Q
