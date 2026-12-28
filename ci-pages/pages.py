W = '.frame(width: 160, height: 100).background("#242424")'
BOX = 'Rect().fill("#cc6633").frame(width: 44, height: 36)'
STILL = 'Rect().fill("#33cc66").frame(width: 20, height: 20)'
go, move = ({"handle": {"name": n, "args": []}} for n in ("go", "move"))
GLIDE = [go, {"advance": 600}, move, {"advance": 100}, go, {"advance": 90}, {"advance": 60}, {"advance": 700}]
FAR = "state far = false\non move() { far = !far }\n"
def on(view, t="|fade/0.4"): return (FAR + f'ZStack {{ if on {{ {view}.transition("{t}").animation(0.4) }} {STILL}.offset(x: 60, y: 30) }}{W}\n', GLIDE)
HOW = {"offset": ".offset(y: far ? 14 : 0)", "offset both ways": ".offset(x: far ? 14 : 0, y: far ? 9 : -5)", "scale": ".scale(far ? 0.6 : 1)", "rotation": ".rotation(far ? 40 : 0)", "opacity": ".opacity(far ? 0.2 : 1)", "colour": None, "radius": ".cornerRadius(far ? 16 : 0)", "width": None, "blur": ".blur(far ? 6 : 0)", "border": '.border("#ffffff", far ? 6 : 1)', "scale and offset": ".scale(far ? 0.6 : 1).offset(y: far ? 14 : 0)"}
P = {}
for n, m in HOW.items():
    b = BOX + m if m else 'Rect().fill(far ? "#3366cc" : "#cc6633").frame(width: 44, height: 36)' if n == "colour" else 'Rect().fill("#cc6633").frame(width: far ? 90 : 44, height: 36)'
    b += '.animation(0.5)'
    P[f"{n} of the view itself"] = on(b)
    P[f"{n} of a part"] = on(f'HStack(spacing: 6) {{ {b} {STILL} }}')
    P[f"{n} of a nested part"] = on(f'VStack {{ ZStack {{ {b} }}.frame(width: 100, height: 60).background("#336699") }}')
OFF = HOW["offset"] + ".animation(0.5)"
P["text by offset"] = on(f'HStack(spacing: 6) {{ Text("Ab12").font(size: 15).color("#ffffff"){OFF} {STILL} }}')
P["group by offset"] = on(f'HStack(spacing: 6) {{ VStack(spacing: 2) {{ {STILL} {BOX} }}{OFF} {STILL} }}')
P["round clip by offset"] = on(f'HStack(spacing: 6) {{ ZStack {{ {BOX} }}.frame(width: 40, height: 40).background("#336699").cornerRadius(12).clip(){OFF} {STILL} }}')
P["shadow by offset"] = on(f'HStack(spacing: 6) {{ {BOX}.shadow(radius: 5, y: 2, color: "#ffffff"){OFF} {STILL} }}')
P["part by offset in a view that shrinks"] = on(f'HStack(spacing: 6) {{ {BOX}{OFF} {STILL} }}', "|shrink")
P["part by offset in a view that slides"] = on(f'HStack(spacing: 6) {{ {BOX}{OFF} {STILL} }}', "|slideLeft/0.4")
P["part by a spring"] = on(f'HStack(spacing: 6) {{ {BOX}.offset(y: far ? 14 : 0).animation(spring: 0.5) {STILL} }}')
OFFC = HOW["offset"] + ".animation(0.5)"
P["round clip in the layout"] = on(f'HStack(spacing: 6) {{ ZStack {{ {BOX} }}.frame(width: 40, height: 40).background("#336699").cornerRadius(12).clip().margin(top: far ? 14 : 0).animation(0.5) {STILL} }}')
P["round box by offset"] = on(f'HStack(spacing: 6) {{ {BOX}.cornerRadius(12){OFFC} {STILL} }}')
P["round clip changes its radius"] = on(f'HStack(spacing: 6) {{ ZStack {{ {BOX} }}.frame(width: 40, height: 40).background("#336699").cornerRadius(far ? 16 : 2).clip().animation(0.5) {STILL} }}')
P["hex offset"] = ('state near = true\non move() { near = !near }\nZStack { if shown { ZStack { Rect().fill("#ffffff").frame(width: 8, height: 8).offset(x: near ? -12 : 12).animation(0.8) }.frame(width: 40, height: 40).transition("|fade/4/linear") } }.frame(width: 40, height: 40).background("#000000")\n', [move, {"advance": 100}, go, {"advance": 90}, {"advance": 400}])
PAGES = {k: v for k, v in P.items() if k in ('round clip in the layout', 'round clip changes its radius', 'round box by offset', 'hex offset')}
