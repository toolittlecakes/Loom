W = '.frame(width: 160, height: 100).background("#242424")'
B = 'Rect().fill("#cc6633").frame(width: 30, height: 20)'
T = 'Text("Ab12").font(size: 15).color("#ffffff")'
CARD = f'VStack(spacing: 0) {{ {T} {B} }}'
SHADE = '.shadow(radius: 5, y: 2, color: "#ffffff")'
def box(inner, round='.cornerRadius(20).clip()', more=""): return f'ZStack {{ ZStack {{ {inner} }}.frame(width: 110, height: 60).background("#003399"){round}{more} }}{W}\n'
def leaves(view, t="|slideLeft/0.4"): return f'if on {{ {view}.transition("{t}").animation(0.4) }}'
P = {}
for n, t in {"slides left": "|slideLeft/0.4", "slides right": "|slideRight/0.4", "fades and moves": "|fade/0.4+x-40", "moves up": "|fade/0.4+y-30", "grows": "|shrink@2.4", "springs": "grow|springShrink", "goes both ways": "slideRight/0.3|slideLeft/0.3"}.items():
    for m, v in {"box": B, "text": T, "card": CARD, "round box": B + '.cornerRadius(6)', "bordered box": B + '.border("#ffffff", 3)', "shaded box": B + SHADE, "gradient": 'Rect().gradient(colors: ["#ff0000", "#00ff00"]).frame(width: 30, height: 20)'}.items():
        P[f"{m} {n}"] = box(leaves(v, t))
P["card with a clip of its own"] = box(leaves(f'ZStack {{ {CARD} }}.frame(width: 34, height: 30).background("#33cc66").cornerRadius(6).clip()'))
P["see-through card"] = box(leaves(CARD + '.opacity(0.5)'))
P["blurred part"] = box(leaves(f'HStack(spacing: 2) {{ {B}.blur(6) {B} }}'))
P["turned part"] = box(leaves(f'HStack(spacing: 2) {{ {B}.rotation(20) {B} }}'))
P["see-through part"] = box(leaves(f'HStack(spacing: 2) {{ ZStack {{ {B} {T} }}.opacity(0.5) {B} }}'))
P["blended part"] = box(leaves(f'HStack(spacing: 2) {{ {B}.blend("screen") {B} }}'))
P["shaded card"] = box(leaves(CARD + '.background("#33cc66")' + SHADE))
P["box in two round clips"] = box(f'ZStack {{ {leaves(B)} }}.frame(width: 60, height: 40).background("#336699").cornerRadius(12).clip()')
P["box behind a corner that rests"] = box(leaves(B + '.offset(x: -40, y: -20)', "|shrink"))
P["shaded box behind a corner"] = box(leaves(B + SHADE + '.offset(x: -35, y: -16)', "|shrink"))
P["smooth corners"] = box(leaves(CARD), '.cornerRadius(20, curve: "continuous").clip()')
P["row of a list"] = f'ScrollView {{ List(spacing: 2) {{ for i in on ? [0, 1, 2] : [1, 2] key i {{ ZStack {{ {B} }}.frame(width: 60, height: 24).background("#335577").transition("|slideLeft/0.4") }} }} }}.frame(width: 110, height: 60).background("#003399").cornerRadius(20).clip()\n'
ROWS = 'for i in range(0, 8) key i { Rect().fill(i % 2 == 0 ? "#cc6633" : "#33cc66").frame(width: 60, height: 16) }'
P["scroll inside a round card"] = box(leaves(f'ScrollView {{ VStack(spacing: 3) {{ {ROWS} }} }}.frame(width: 110, height: 60)', "|slideBottom/0.4"))
P["clipped wide box in a round card"] = box(leaves('ZStack { Rect().fill("#cc6633").frame(width: 150, height: 20) }.frame(width: 110, height: 60).clip()'))
P["see-through pair of one size"] = box(leaves('ZStack { Rect().fill("#ff0000").frame(width: 40, height: 20) Rect().fill("#0000ff").opacity(0.5).frame(width: 40, height: 20) }.opacity(0.5)', "|shrink"), '.gradient(colors: ["#113355", "#557799"]).cornerRadius(20).clip()')
P["dimmed button"] = box(leaves('Rect().fill("#cc6633").frame(width: 40, height: 20).border("#ffffff", 2).opacity(0.5)', "|shrink"), '.gradient(colors: ["#113355", "#557799"]).cornerRadius(20).clip()')
P["shimmer into a corner"] = box(leaves(f'VStack(spacing: 0) {{ {T}.mask("shimmer") {B} }}'))
P["hex corner"] = 'ZStack { if shown { Rect().fill("#ffffff").frame(width: 10, height: 6).offset(y: -17).transition("|fade/1/linear+x-30") } }.frame(width: 40, height: 40).background("#000000").cornerRadius(8).clip()\n'
for n, t in {"to the left": "|slideLeft/0.4", "to the top": "|fade/0.4+y-20", "smaller": "|shrink"}.items():
    P[f"a list scrolls away {n}"] = box(leaves(f'ScrollView {{ VStack(spacing: 3) {{ {ROWS} }} }}.frame(width: 110, height: 60)', t))
    P[f"a small list leaves {n}"] = box(leaves(f'ScrollView {{ VStack(spacing: 3) {{ {ROWS} }} }}.frame(width: 70, height: 40)', t))
    P[f"a clip larger than the card leaves {n}"] = box(leaves(f'ZStack {{ Rect().fill("#cc6633").frame(width: 150, height: 20) }}.frame(width: 130, height: 60).clip()', t))
for n, t in {"to the left": "|slideLeft/0.4", "by 30": "|fade/0.4+x-30", "smaller": "|shrink"}.items():
    P[f"a box under a shimmer leaves {n}"] = box(leaves('Rect().fill("#cc6633").frame(width: 60, height: 20).mask("shimmer")', t))
    P[f"a box cut by a clip larger than the card leaves {n}"] = box(leaves('ZStack { Rect().fill("#cc6633").frame(width: 130, height: 60) }.frame(width: 130, height: 60).clip()', t))
    P[f"a box in a small round clip leaves {n}"] = box(leaves(f'ZStack {{ Rect().fill("#cc6633").frame(width: 34, height: 30) }}.frame(width: 34, height: 30).background("#33cc66").cornerRadius(10).clip()', t))
    P[f"a small round clip in a corner leaves {n}"] = box(leaves(f'ZStack {{ Rect().fill("#cc6633").frame(width: 34, height: 30) }}.frame(width: 34, height: 30).cornerRadius(10).clip().offset(x: -36, y: -14)', t))
PAGES = {k: v for k, v in P.items() if ('leaves ' in k and 'shimmer' not in k and 'cut by' not in k and 'small round' not in k) or 'scrolls away' in k or k in ('shaded box behind a corner', 'blurred part')}
