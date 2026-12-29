go, move = ({"handle": {"name": n, "args": []}} for n in ("go", "move"))
T = [move, {"advance": 100}, {"advance": 200}, go, {"advance": 500}, {"advance": 500}]
def inner(v): return (f'state near = true\non move() {{ near = !near }}\nZStack {{ if shown {{ ZStack {{ {v} }}.transition("|fade/4/linear") }} }}.frame(width: 40, height: 40).background("#000000")\n', T)
B = 'Rect().fill("#ffffff").frame(width: 16, height: 16).blur(2).offset(x: near ? 14 : 0).animation(duration: 1, curve: "linear")'
C = f'ZStack {{ {B} }}.frame(width: 28, height: 28)'
PAGES = {"hex blur in a straight clip": inner(C + '.clip()'), "hex blur in a round clip": inner(C + '.cornerRadius(8).clip()')}
