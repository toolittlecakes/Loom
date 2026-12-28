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
PAGES = P
