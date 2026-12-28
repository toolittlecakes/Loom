W = '.frame(width: 160, height: 100).background("#242424")'
BOX = 'Rect().fill("#cc6633").frame(width: 44, height: 36)'
STILL = 'Rect().fill("#33cc66").frame(width: 20, height: 20)'
go, move = ({"handle": {"name": n, "args": []}} for n in ("go", "move"))
GLIDE = [go, {"advance": 600}, move, {"advance": 100}, go, {"advance": 90}, {"advance": 60}, {"advance": 700}]
FAR = "state far = false\non move() { far = !far }\n"
def on(view, t="|fade/0.4"): return (FAR + f'ZStack {{ if on {{ {view}.transition("{t}").animation(0.4) }} {STILL}.offset(x: 60, y: 30) }}{W}\n', GLIDE)
HOW = {"offset": ".offset(y: far ? 14 : 0)", "offset both ways": ".offset(x: far ? 14 : 0, y: far ? 9 : -5)", "scale": ".scale(far ? 0.6 : 1)", "rotation": ".rotation(far ? 40 : 0)", "opacity": ".opacity(far ? 0.2 : 1)", "colour": None, "radius": ".cornerRadius(far ? 16 : 0)", "width": None, "blur": ".blur(far ? 6 : 0)", "border": '.border("#ffffff", far ? 6 : 1)', "scale and offset": ".scale(far ? 0.6 : 1).offset(y: far ? 14 : 0)"}
P = {}
UNDER = 'HStack(spacing: 0) { Rect().fill("#cc33aa").frame(width: 80, height: 100) Rect().fill("#33aacc").frame(width: 80, height: 100) }'
CARD = f'ZStack {{ {BOX} {STILL} }}.frame(width: 70, height: 50).background("#336699")'
ONE = f'{BOX}'
STEPS = [go, {"advance": 600}, go, {"advance": 90}, {"advance": 60}, {"advance": 700}]
BACK = [go, {"advance": 600}, go, {"advance": 90}, go, {"advance": 60}, {"advance": 700}]
def over(view, t, steps, under=UNDER): return (f'ZStack {{ {under} if on {{ {view}.transition("{t}").animation(0.4) }} }}{W}\n', steps)
for n, v in {"card": CARD, "box": ONE, "round card": CARD + ".cornerRadius(14).clip()"}.items():
    for t in ("|fade/0.4", "|slideLeft/0.4", "|slideDown/0.4", "|shrink", "fade/0.4"):
        P[f"half {n} over colours {t}"] = over(v + ".opacity(0.5)", t, STEPS)
        P[f"half {n} over colours comes back {t}"] = over(v + ".opacity(0.5)", t, BACK)
    P[f"half {n} on the page slides"] = over(v + ".opacity(0.5)", "|slideLeft/0.4", STEPS, "")
    P[f"half {n} slides over a small box"] = over(v + ".opacity(0.5)", "|slideLeft/0.4", STEPS, f'{STILL}.offset(x: -50)')
    P[f"half {n} in a view slides over a small box"] = over(f'VStack(spacing: 2) {{ {v}.opacity(0.5) {STILL} }}', "|slideLeft/0.4", STEPS, f'{STILL}.offset(x: -50)')
P["half card swapped for another"] = (f'ZStack {{ if on {{ {CARD}.opacity(0.5).transition("fade/0.4") }} else {{ {BOX}.frame(width: 100, height: 70).transition("fade/0.4") }} }}.animation(0.4){W}\n', STEPS)
BOXLEFT = f'{STILL}.offset(x: -50)'
TEXTED = f'ZStack {{ {BOX} Text("Ab12").font(size: 15).color("#ffffff") }}.frame(width: 70, height: 50).background("#336699")'
SL = "|slideLeft/0.4"
P["half card with a text over a small box"] = over(TEXTED + ".opacity(0.5)", SL, STEPS, BOXLEFT)
P["half card with a text over a text"] = over(TEXTED + ".opacity(0.5)", SL, STEPS, 'Text("Wide words here").font(size: 15).color("#ffffff").offset(x: -40)')
P["half card in a half card over a small box"] = over(f'ZStack {{ {CARD}.opacity(0.5) }}.frame(width: 90, height: 70).background("#663333").opacity(0.7)', SL, STEPS, BOXLEFT)
P["half card on a plate over a small box"] = over(f'ZStack {{ {CARD}.opacity(0.5) }}.frame(width: 90, height: 70).background("#663333")', SL, STEPS, BOXLEFT)
P["two half cards over a small box"] = over(f'VStack(spacing: 4) {{ {CARD}.opacity(0.5) {CARD}.opacity(0.3) }}', SL, STEPS, BOXLEFT)
P["half card comes back over a small box"] = over(CARD + ".opacity(0.5)", SL, BACK, BOXLEFT)
P["half card shrinks over a small box"] = over(CARD + ".opacity(0.5)", "|shrink", STEPS, f'{STILL}.offset(x: -30)')
P["half card with a shadow over a small box"] = over(CARD + '.shadow(radius: 5, y: 2, color: "#ffffff").opacity(0.5)', SL, STEPS, BOXLEFT)
P["half card with a border over a small box"] = over(CARD + '.border("#ffffff", 2).opacity(0.5)', SL, STEPS, BOXLEFT)
P["half card in a round view over a small box"] = over(f'ZStack {{ {CARD}.opacity(0.5) }}.frame(width: 90, height: 70).cornerRadius(14).clip()', SL, STEPS, BOXLEFT)
P["half card in a scaled group over a small box"] = (f'ZStack {{ {BOXLEFT} ZStack {{ if on {{ {CARD}.opacity(0.5).transition("{SL}").animation(0.4) }} }}.scale(1.2) }}{W}\n', STEPS)
P["half card in a turned group over a small box"] = (f'ZStack {{ {BOXLEFT} ZStack {{ if on {{ {CARD}.opacity(0.5).transition("{SL}").animation(0.4) }} }}.rotation(30) }}{W}\n', STEPS)
P["dimming card slides over a small box"] = (FAR + f'ZStack {{ {BOXLEFT} if on {{ {CARD}.opacity(far ? 0.2 : 1).animation(0.5).transition("{SL}").animation(0.4) }} }}{W}\n', GLIDE)
P["dimming card in a view slides over a small box"] = (FAR + f'ZStack {{ {BOXLEFT} if on {{ VStack(spacing: 2) {{ {CARD}.opacity(far ? 0.2 : 1).animation(0.5) {STILL} }}.transition("{SL}").animation(0.4) }} }}{W}\n', GLIDE)
P["half cards in a list go out"] = over(f'VStack(spacing: 0) {{ {CARD}.opacity(0.5) {CARD}.opacity(0.5) }}', "|fade/0.4", STEPS, BOXLEFT)
P["half card moves with its part"] = (FAR + f'ZStack {{ {BOXLEFT} if on {{ ZStack {{ {BOX}.offset(y: far ? 14 : 0).animation(0.5) }}.frame(width: 70, height: 50).background("#336699").opacity(0.5).transition("{SL}").animation(0.4) }} }}{W}\n', GLIDE)
R = lambda c, w, h=None: f'Rect().fill("{c}").frame(width: {w}, height: {h or w})'
for n, b in {"alone": '{0}', "in a view": 'VStack(spacing: 0) {{ {0} }}.frame(width: 24, height: 24)'}.items():
    card = "ZStack { " + R("#0000ff", 20) + " " + R("#ff0000", 10) + " }.frame(width: 20, height: 20).opacity(0.5)"
    P[f"hex sheet {n}"] = ('ZStack { ' + R("#00ff00", 8, 40) + '.offset(x: -16) if shown { ' + b.format(card) + '.transition("|slideLeft/4/linear") } }.frame(width: 40, height: 40).background("#000000")\n', [go, {"advance": 90}, {"advance": 1900}])

UP = ".opacity(far ? 1 : 0.0779495).animation(0.5)"
LONG = [go, {"advance": 600}, move, {"advance": 200}, go, {"advance": 150}, {"advance": 170}, {"advance": 60}, {"advance": 700}]
for t in ("|slideLeft/0.6", "|fade/0.6"):
    P[f"card reaches full opacity {t}"] = (FAR + f'ZStack {{ {BOXLEFT} if on {{ VStack(spacing: 2) {{ {CARD}{UP} {STILL} }}.transition("{t}").animation(0.4) }} }}{W}\n', LONG)
    P[f"card itself reaches full opacity {t}"] = (FAR + f'ZStack {{ {BOXLEFT} if on {{ {CARD}{UP}.transition("{t}").animation(0.4) }} }}{W}\n', LONG)
    for n, v in {"card with a shimmer": CARD + '.mask("shimmer").opacity(0.5)', "stack that starts with a shimmer": f'ZStack {{ {BOX}.mask("shimmer") {STILL} }}.opacity(0.5)', "shimmer over a half card": CARD + '.opacity(0.5).mask("shimmer")', "stack that ends with a shimmer": f'ZStack {{ {STILL} {BOX}.mask("shimmer") }}.opacity(0.5)'}.items():
        P[f"half {n} {t}"] = over(v, t, STEPS, BOXLEFT)
        P[f"half {n} in a view {t}"] = over(f'VStack(spacing: 2) {{ {v} {STILL} }}', t, STEPS, BOXLEFT)
    NEW = 'if far { Rect().fill("#ffcc00").frame(width: 30, height: 14).transition("fade/0.4") }'
    BOTH = [go, {"advance": 600}, {"handle": {"name": "both", "args": []}}, {"advance": 90}, {"advance": 60}, {"advance": 100}, {"advance": 700}]
    HEAD = "state far = false\non both() { withAnimation(0.4) { far = true on = false } }\n"
    for n, v in {"before a half card": f'VStack(spacing: 2) {{ {NEW} {CARD}.opacity(0.5) }}', "first in a half card": f'VStack(spacing: 2) {{ ZStack {{ {NEW} {CARD} }}.opacity(0.5) {STILL} }}', "last in a half card": f'VStack(spacing: 2) {{ ZStack {{ {CARD} {NEW} }}.opacity(0.5) {STILL} }}'}.items():
        P[f"a box arrives {n} {t}"] = (HEAD + f'ZStack {{ {BOXLEFT} if on {{ {v}.transition("{t}").animation(0.4) }} }}{W}\n', BOTH)
P["hex full opacity"] = ('state near = true\non move() { near = !near }\nZStack { if shown { ZStack { ' + R("#0000ff", 40) + " " + R("#ff0000", 14) + ' }.opacity(near ? 0.0779495 : 1).animation(0.3).transition("|slideLeft/4/linear") } }.frame(width: 40, height: 40).background("#000000")\n', [move, {"advance": 100}, go, {"advance": 90}, {"advance": 400}])
P["hex many"] = ('ZStack { if shown { VStack(spacing: 1) { ' + " ".join("HStack(spacing: 1) { " + " ".join("ZStack { " + R("#0000ff", 7) + " " + R("#ff0000", 3) + " }.opacity(0.5)" for _ in range(5)) + " }" for _ in range(5)) + ' }.transition("|fade/4/linear") } }.frame(width: 40, height: 40).background("#000000")\n', [go, {"advance": 90}, {"advance": 400}])
for t in ("|fade/0.6", "|slideLeft/0.6"):
    for n, b in {"multiply": "multiply", "screen": "screen", "plusL": "plusL"}.items():
        P[f"half card beside a {n} box {t}"] = over(f'ZStack {{ {CARD}.opacity(0.5) Rect().fill("#ffffff").frame(width: 30, height: 60).blend("{b}") }}', t, STEPS, BOXLEFT)
SEE = P

NS = {}
exec('B = \'Rect().fill("#cc6633").frame(width: 60, height: 40)\'\nW = \'.frame(width: 160, height: 100).background("#242424")\'\nM = \'.mask("shimmer")\'\nT = \'Text("Thinking about it").font(size: 15).color("#ffffff")\'\ndef z(body, tail=""): return f\'ZStack {{ {body} }}{W}{tail}\\n\'\ndef on(view, t="fade/0.3|fade/0.4"): return z(f\'if on {{ {view}.transition("{t}").animation(0.3) }}\')\nCARD = \'VStack(spacing: 2) { Text("Card").font(size: 15).color("#ffffff") Rect().fill("#33cc66").frame(width: 30, height: 8) }.frame(width: 70, height: 50).background("#003399")\'\nP = {}\nfor t in ("fade/0.3|fade/0.4", "grow|shrink", "slideRight/0.3|slideLeft/0.3", "springGrow|springShrink", "fade+y20|fade+y-20", "fade/0.3|fade/0.4+below"):\n    P["mask " + t] = on(B + M, t)\n    P["mask text " + t] = on(T + M, t)\n    P["mask card " + t] = on(CARD + M, t)\nP["thinking"] = on(T + \'.mask("thinking")\')\nP["sweep"] = on(B + \'.mask("sweep")\')\nP["mask child"] = on(f\'VStack(spacing: 4) {{ Rect().fill("#33cc66").frame(width: 20, height: 10) {T}{M} Rect().fill("#ffffff").frame(width: 30, height: 10) }}\')\nP["mask child shrinks"] = on(f\'VStack(spacing: 4) {{ Rect().fill("#33cc66").frame(width: 20, height: 10) {T}{M} Rect().fill("#ffffff").frame(width: 30, height: 10) }}\', "grow@0.5|shrink@0.5")\nP["two masks"] = on(f\'VStack(spacing: 4) {{ {T}{M} Rect().fill("#ffffff").frame(width: 30, height: 10) {T}{M} }}\')\nP["mask in a mask"] = on(f\'VStack(spacing: 4) {{ {T}{M} {B} }}{M}\')\nP["mask see-through"] = on(T + M + \'.opacity(0.5)\')\nP["mask card see-through"] = on(CARD + M + \'.opacity(0.5)\')\nP["mask round"] = on(B + \'.cornerRadius(12)\' + M)\nP["mask turned"] = on(B + M + \'.rotation(20)\')\nP["mask in a round clip"] = z(f\'ZStack {{ if on {{ {B}{M}.transition("|fade/0.4").animation(0.3) }} }}.frame(width: 50, height: 60).background("#003399").cornerRadius(16).clip()\')\nP["mask in a scaled view"] = z(f\'ZStack {{ if on {{ {B}{M}.transition("|fade/0.4").animation(0.3) }} }}.frame(width: 90, height: 70).background("#003399").scale(1.2)\')\nP["mask beside others"] = z(f\'HStack(spacing: 5) {{ Rect().fill("#ffffff").frame(width: 20, height: 40) if on {{ {T}{M}.transition("fade/0.3|fade/0.4") }} Rect().fill("#33cc66").frame(width: 20, height: 40) }}\')\nP["mask with a leaving child"] = z(f\'ZStack {{ {B} if on {{ Rect().fill("#ffffff").frame(width: 30, height: 20).transition("|fade/0.4") }} }}{M}\')\nP["mask leaves with a child"] = on(f\'ZStack {{ {B} if on {{ Rect().fill("#ffffff").frame(width: 30, height: 20).transition("|fade/0.4") }} }}{M}\')\nP["mask in a list"] = f\'ScrollView {{ List(spacing: 2) {{ for i in on ? [0, 1, 2] : [1, 2] key i {{ Text("Row \\\\(i)").font(size: 15).color("#ffffff").frame(width: 160, height: 24).background("#335577"){M}.transition("fade/0.3|fade/0.4") }} }} }}{W}\\n\'\nP["mask replaced"] = z(f\'if on {{ {T}{M}.transition("fade/0.2|fade/0.3") }} else {{ Text("Here it is").font(size: 15).color("#ffffff").transition("fade/0.2|fade/0.3") }}\')\nP["mask stays"] = z(B + M + \'.offset(x: on ? 20 : 0).animation(0.3)\')\nP["mask in a see-through stack"] = on(f\'ZStack {{ {B} Rect().fill("#33cc66").frame(width: 30, height: 30) {T}{M} }}.opacity(0.5)\', "|fade/0.4")\nP["mask over a see-through text"] = on(T + \'.opacity(0.6)\' + M, "|fade/0.4")\nP["mask in a blur"] = on(f\'VStack {{ {T}{M} }}.blur(6)\', "|fade/0.4")\nP["mask in a turned stack"] = on(f\'VStack {{ {B} {T}{M} }}.rotation(20)\', "|fade/0.4")\nP["mask beside joined glass"] = on(f\'VStack {{ HStack(spacing: 6) {{ ZStack {{}}.frame(width: 50, height: 28).glass(radius: 14) ZStack {{}}.frame(width: 50, height: 28).glass(radius: 14) }}.glassGroup(spacing: 24) {T}{M} }}\', "|fade/0.4")\nP["mask with a shadow"] = on(B + \'.shadow(radius: 6, y: 3, color: "#ffffff")\' + M, "|fade/0.4")\nP["mask over glass"] = on(f\'HStack {{ {T} ZStack {{}}.frame(width: 40, height: 24).glass(radius: 8) }}{M}\', "|fade/0.4")\nP["mask over a mask"] = on(f\'HStack {{ Text("Loading").color("#ffffff") ZStack {{ Rect().fill("#cc6633") Text("AB").color("#ffffff") }}.frame(width: 30, height: 30).mask("circle") }}{M}\', "|fade/0.4")\nP["hex shimmer"] = \'ZStack { if shown { Rect().fill("#ffffff").frame(width: 40, height: 40).mask("shimmer").transition("|fade/2/linear") } }.frame(width: 40, height: 40).background("#000000")\\n\'\nPAGES = P\n', NS)
PAGES = {**{'sweep ' + k: v for k, v in NS['PAGES'].items()}, **SEE}

def lit(o): return ('state near = true\non move() { near = !near }\nZStack { if shown { VStack(spacing: 0) { ZStack { ' + R("#0000ff", 36) + " " + R("#ff0000", 10) + ' }.opacity(near ? 0.0779495 : 1).animation(0.3) }.frame(width: 40, height: 40).transition("|slideLeft/4/linear") } }.frame(width: 40, height: 40).background("#000000")\n', [move, {"advance": 20}, go, {"advance": 90}, {"advance": 400}])
PAGES = {"hex full in a view": lit(0)}
