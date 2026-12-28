W = '.frame(width: 160, height: 100).background("#242424")'
BOX = 'Rect().fill("#cc6633").frame(width: 44, height: 36)'
STILL = 'Rect().fill("#33cc66").frame(width: 20, height: 20)'
go, move = ({"handle": {"name": n, "args": []}} for n in ("go", "move"))
GLIDE = [go, {"advance": 600}, move, {"advance": 100}, go, {"advance": 90}, {"advance": 60}, {"advance": 700}]
FAR = "state far = false\non move() { far = !far }\n"
def on(view, t="|fade/0.4"): return (FAR + f'ZStack {{ if on {{ {view}.transition("{t}").animation(0.4) }} {STILL}.offset(x: 60, y: 30) }}{W}\n', GLIDE)
HOW = {"offset": ".offset(y: far ? 14 : 0)", "offset both ways": ".offset(x: far ? 14 : 0, y: far ? 9 : -5)", "scale": ".scale(far ? 0.6 : 1)", "rotation": ".rotation(far ? 40 : 0)", "opacity": ".opacity(far ? 0.2 : 1)", "colour": None, "radius": ".cornerRadius(far ? 16 : 0)", "width": None, "blur": ".blur(far ? 6 : 0)", "border": '.border("#ffffff", far ? 6 : 1)', "scale and offset": ".scale(far ? 0.6 : 1).offset(y: far ? 14 : 0)"}
P = {}
CARD = f'ZStack {{ {BOX} Text("Ab12").font(size: 15).color("#ffffff") }}.frame(width: 70, height: 50).background("#336699")'
ROW = f'HStack(spacing: 0) {{ {STILL} {BOX} }}'
for n, m in {"dims": ".opacity(far ? 0.2 : 1)", "lights up": ".opacity(far ? 1 : 0.3)", "goes out": ".opacity(far ? 0 : 1)", "comes from nothing": ".opacity(far ? 1 : 0)"}.items():
    m += ".animation(0.5)"
    P[f"the view itself {n}"] = on(BOX + m)
    P[f"a part {n}"] = on(f'HStack(spacing: 6) {{ {BOX}{m} {STILL} }}')
    P[f"a text {n}"] = on(f'HStack(spacing: 6) {{ Text("Ab12").font(size: 15).color("#ffffff"){m} {STILL} }}')
    P[f"a card {n}"] = on(f'HStack(spacing: 6) {{ {CARD}{m} {STILL} }}')
    P[f"a row without a plate {n}"] = on(f'HStack(spacing: 6) {{ {ROW}{m} {STILL} }}')
    P[f"a round card {n}"] = on(f'HStack(spacing: 6) {{ {CARD}.cornerRadius(14).clip(){m} {STILL} }}')
    P[f"a part in a round card {n}"] = on(f'ZStack {{ {BOX}{m} }}.frame(width: 90, height: 60).background("#336699").cornerRadius(14).clip()')
    P[f"a card with a shadow {n}"] = on(f'HStack(spacing: 6) {{ {CARD}.shadow(radius: 5, y: 2, color: "#ffffff"){m} {STILL} }}')
P["a part dims in a card that dims"] = on(f'HStack(spacing: 6) {{ ZStack {{ {BOX}.opacity(far ? 0.2 : 1).animation(0.5) }}.frame(width: 70, height: 50).background("#336699").opacity(far ? 0.4 : 1).animation(0.5) {STILL} }}')
P["two parts dim"] = on(f'HStack(spacing: 6) {{ {BOX}.opacity(far ? 0.2 : 1).animation(0.5) {STILL}.opacity(far ? 1 : 0.3).animation(0.8) }}')
P["a part dims in a view that shrinks"] = on(f'HStack(spacing: 6) {{ {BOX}.opacity(far ? 0.2 : 1).animation(0.5) {STILL} }}', "|shrink")
P["a see-through part stays"] = on(f'HStack(spacing: 6) {{ {BOX}.opacity(0.5) {STILL} }}')
P["hex opacity"] = ('state near = true\non move() { near = !near }\nZStack { if shown { ZStack { Rect().fill("#ffffff").frame(width: 30, height: 30).opacity(near ? 1 : 0.2).animation(0.8) }.frame(width: 40, height: 40).transition("|fade/4/linear") } }.frame(width: 40, height: 40).background("#000000")\n', [move, {"advance": 100}, go, {"advance": 90}, {"advance": 400}])
PAGES = P
