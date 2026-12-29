go, move = ({"handle": {"name": n, "args": []}} for n in ("go", "move"))
T = [move, {"advance": 100}, go, {"advance": 90}]
STILL = 'Rect().fill("#ffffff").frame(width: 6, height: 6).blur(1.5)'
MOVED = STILL + '.offset(x: near ? 3 : 0).animation(duration: 8, curve: "linear")'
def grid(n):
    cells = [MOVED] * n + [STILL] * (16 - n)
    rows = " ".join("HStack(spacing: 3) { " + " ".join(cells[i:i + 4]) + " }" for i in range(0, 16, 4))
    return (f'state near = true\non move() {{ near = !near }}\nZStack {{ if shown {{ VStack(spacing: 3) {{ {rows} }}.transition("|fade/100/linear") }} }}.frame(width: 40, height: 40).background("#000000")\n', T)
PAGES = {"hex cost all move": grid(16), "hex cost one moves": grid(1)}

PAGES = dict(list(PAGES.items())[0::1])
