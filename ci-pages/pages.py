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
PAGES = P
