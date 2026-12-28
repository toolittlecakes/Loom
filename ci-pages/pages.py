B = 'Rect().fill("#cc6633").frame(width: 60, height: 40)'
W = '.frame(width: 160, height: 100).background("#242424")'
def z(body, tail=""): return f'ZStack {{ {body} }}{W}{tail}\n'
A = '.animation(duration: 0.3, curve: "easeOut")'
L = '.animation(duration: 0.3, curve: "linear")'
P = {}
# one value that animates
for name, m in {
 "size": '.frame(width: on ? 120 : 60, height: on ? 70 : 40)', "opacity": '.opacity(on ? 0.3 : 1)', "offset": '.offset(x: on ? 30 : 0, y: on ? 11.5 : 0)',
 "scale": '.scale(on ? 1.5 : 1)', "scale leading": '.anchor(.leading).scale(x: on ? 1.4 : 0.3)', "rotation": '.rotation(on ? 50 : 0)',
 "corner": '.cornerRadius(on ? 20 : 4)', "corner continuous": '.cornerRadius(on ? 18 : 4, curve: "continuous")', "corners apart": '.cornerRadius(6).cornerRadius(topLeading: on ? 20 : 2)',
 "border": '.border("#ffffff", on ? 5 : 1)', "border colour": '.cornerRadius(8).border(on ? "#ffffff" : "#ff0000", 3)', "shadow": '.shadow(radius: on ? 10 : 2, y: on ? 5 : 0, color: "#ffffff")',
 "blur": '.blur(on ? 6 : 0)', "rotation3D": '.rotation3D(y: on ? 50 : 0, perspective: 300)', "blend": '.blend("screen").opacity(on ? 0.5 : 1)',
 "colorAnimation": '.border(on ? "#ffffff" : "#112233", 2).colorAnimation(duration: 0.2).offset(x: on ? 20 : 0)',
}.items():
    P["move " + name] = z(B + m + A)
P["move fill"] = z('Rect().fill(on ? "#33cc66" : "#cc6633").frame(width: 60, height: 40)' + A)
P["move gradient"] = z('Rect().gradient(colors: on ? ["#33cc66", "#0000ff"] : ["#cc6633", "#ffff00"]).frame(width: 90, height: 60)' + A)
for t in ("radial", "conic"): P["gradient " + t] = z(f'Rect().gradient(type: "{t}", colors: ["#33cc66", "#0000ff", "#33cc66"]).frame(width: on ? 120 : 60, height: 60)' + A)
for c in (".spring", ".bouncy", ".smooth", ".snappy", ".interactive", ".easeInOut"): P["curve " + c] = z(B + f'.offset(x: on ? 40 : -40).animation({c})')
P["curve cubic"] = z(B + '.offset(x: on ? 40 : -40).animation(duration: 0.4, curve: cubicBezier(0.3, 1.4, 0.6, 1))')
P["curve delay"] = z('HStack(spacing: 4) { for i in range(4) key i { Rect().fill("#cc6633").frame(width: 20, height: 20).offset(y: on ? 20 : -20).animation(duration: 0.2, delay: i * 0.05) } }')
P["parent and child move"] = z('ZStack { Rect().fill("#ffffff").frame(width: 20, height: 20).offset(x: on ? -10 : 10)' + L + ' }.frame(width: 60, height: 40).background("#cc6633").rotation(on ? 30 : 0)' + A)
P["see-through parent, moving child"] = z('ZStack { Rect().fill("#ffffff").frame(width: 40, height: 30).offset(x: on ? -10 : 10)' + L + ' Rect().fill("#0033ff").frame(width: 20, height: 40) }.opacity(on ? 0.4 : 0.9)' + A)
# coming and going
T = ["fade", "pop", "slide", "bounce", "slideLeading"]
for t in T: P["named " + t] = z(f'if on {{ {B}.transition(.{t}).animation(0.3) }}')
for t in ("grow|shrink", "springGrow|springShrink", "softGrow|softShrink", "grow@0.5|shrink@0.5", "fade+blur6|fade+blur6", "|fade/0.3+x20", "fade+x-40/0.3|fade/0.3+y20", "slideRight/0.4/spring|slideLeft/0.3", "slideBottomFade/0.3|slideTopFade/0.3", "slideTop@30/0.3|slideBottom@30/0.3", "fade/0.25/easeOut|fade/0.25/spring", "springGrow@0.01+x30|fade/0.2/easeOut", "fade|shrink@0.01+x20"):
    P["side " + t] = z(f'if on {{ {B}.transition("{t}").animation(0.3) }}')
    P["side clipped round " + t] = z(f'ZStack {{ if on {{ {B}.transition("{t}").animation(0.3) }} }}.frame(width: 80, height: 60).background("#003399").cornerRadius(16).clip()')
for n, m in {"rounded": '.cornerRadius(12)', "border": '.cornerRadius(9).border("#ffffff", 3)', "shadow": '.shadow(radius: 6, y: 3, color: "#ffffff")', "gradient": '.gradient(colors: ["#ff0000", "#0000ff"])', "rotated": '.rotation(20)', "blurred": '.blur(3)', "see-through": '.opacity(0.5)', "scaled": '.scale(0.7)', "3D": '.rotation3D(y: 40, perspective: 300)', "mask": '.mask("shimmer")'}.items():
    for t in ("grow|shrink", "slideRight/0.3|slideLeft/0.3"): P[f"{n} {t}"] = z(f'if on {{ {B}{m}.transition("{t}").animation(0.3) }}')
P["replacement"] = z('for i in [on ? 1 : 2] key i { Rect().fill(i == 1 ? "#33cc66" : "#cc6633").frame(width: 60, height: 40).transition("grow|shrink").animation(0.3) }')
P["below"] = z('for i in [on ? 4 : 3] key i { Rect().fill(i == 4 ? "#33cc66" : "#cc6633").frame(width: 60 + i * 5, height: 40).transition("fade/0.3|fade/0.3+below").id("tip_\\(i)") }')
# text and content
for c in ("push", "pushUp", "pushNumeric", "fade", "textMorph", "stream"):
    P["text " + c] = z(f'Text(on ? "128 items" : "99 item").font(size: 17).color("#ffffff").contentTransition("{c}").animation(0.3)')
    P["text two lines " + c] = z(f'Text(on ? "a long text that needs two lines" : "short").font(size: 15).color("#ffffff").frame(width: 120).contentTransition("{c}").animation(0.3)')
for c in ("fade", "pushFromLeft", "pushFromRight", "moveInFromTop", "flip"):
    P["content " + c] = z(f'ZStack {{ if on {{ Rect().fill("#33cc66").frame(width: 80, height: 50).id("a") }} else {{ Rect().fill("#cc6633").frame(width: 80, height: 50).id("b") }} }}.contentTransition("{c}").animation(0.3)')
    P["content rounded clip " + c] = z(f'ZStack {{ ZStack {{ if on {{ Rect().fill("#33cc66").frame(width: 80, height: 50).id("a") }} else {{ Text("Old").color("#ffffff").frame(width: 80, height: 50).background("#cc6633").id("b") }} }}.contentTransition("{c}").animation(0.3) }}.cornerRadius(14).clip()')
P["matched"] = z('if on { Rect().fill("#33cc66").frame(width: 130, height: 80).cornerRadius(20).matchedGeometry("m").animation(0.3) } else { Rect().fill("#cc6633").frame(width: 40, height: 40).offset(x: -40).matchedGeometry("m").animation(0.3) }')
# stacks and lists
row = 'Text("Row \\(i)").font(size: 13).color("#ffffff").frame(width: 160, height: 22).background(i % 2 == 0 ? "#335577" : "#775533")'
for n, d in {"insert": 'on ? [0, 9, 1, 2] : [0, 1, 2]', "remove first": 'on ? [1, 2, 3] : [0, 1, 2, 3]', "swap": 'on ? [2, 1, 0, 3] : [0, 1, 2, 3]', "replace all": 'on ? [4, 5, 6] : [0, 1, 2]', "swap and remove": 'on ? [3, 0] : [0, 1, 2, 3]'}.items():
    for t in ("fade", "grow@0.9|shrink@0.9", "slideRight/0.3|slideLeft/0.3"):
        P[f"stack {n} {t}"] = z(f'VStack(spacing: 2) {{ for i in {d} key i {{ {row}.transition("{t}").animation(0.3) }} }}')
        P[f"list {n} {t}"] = f'ScrollView {{ List(spacing: 2) {{ for i in {d} key i {{ {row}.transition("{t}").animation(0.3) }} }} }}{W}\n'
P["wrap reorder"] = z('Wrap(spacing: 4) { for i in (on ? [3, 1, 0, 2, 4] : [0, 1, 2, 3, 4]) key i { Rect().fill(i % 2 == 0 ? "#cc6633" : "#33cc66").frame(width: 30 + i * 6, height: 20).animation(0.3) } }')
P["expand"] = z('VStack(spacing: 0) { Rect().fill("#cc6633").frame(width: 100, height: 20) if on { VStack(spacing: 0) { Text("One").color("#ffffff") Text("Two").color("#ffffff") }.transition(.fade) } }.background("#003399").cornerRadius(10).clip().animation(0.3)')
# keyframes
for n, k in {"rotation": 'rotation: [0, -15, 15, 0]', "scale": 'scale: [1, 1.4, 1]', "width": 'width: [60, 120, 60]', "corner": 'cornerRadius: [0, 20, 0]', "blur": 'blur: [0, 5, 0]', "background": 'background: ["#cc6633", "#33cc66", "#cc6633"]', "mask": 'maskWidth: [10, 60], maskHeight: [10, 40], maskRadius: [5, 0]', "mask out": 'maskWidth: [10, 60], maskHeight: [10, 40], maskRadius: [5, 0], maskInvert: true', "maskRect": 'maskRect: [[0, 0, 20, 40], [0, 0, 60, 40]]', "opacity repeat": 'opacity: [1, 0.2], repeat: 2, autoreverse: true'}.items():
    P["keys " + n] = z(f'{B}.keyframes({k}, duration: 0.5, restart: on)')
P["keys that settle"] = z(B + '.keyframes(scaleY: on ? [1, 1.6] : [], duration: 0.3, repeat: true, autoreverse: true, settle: 0.25)')
P["keys in a leaving view"] = z(f'if on {{ {B}.keyframes(rotation: [0, 90], duration: 0.6, repeat: true).transition("fade/0.2|fade/0.3") }}')
P["scrub"] = z(B + '.keyframes(x: [0, 60], rotation: [0, 90], duration: 1).scrub(by: on ? 0.7 : 0.2)')
# strokes
for n, m in {"trim": '.stroke("#ffffff", 4).trim(0, on ? 1 : 0.3)', "dash": '.stroke("#ffffff", on ? 6 : 2, dash: [6, 4])'}.items(): P["circle " + n] = z('Circle().frame(width: 60, height: 60)' + m + A)
P["path morph"] = z('Path(on ? "M0 0 L40 0 L40 40 L0 40 Z" : "M20 0 L40 20 L20 40 L0 20 Z").fill("#ffffff").frame(width: 60, height: 60)' + A)
P["replicate"] = z('Rect().fill("#ffffff").frame(width: 8, height: 20).replicate(count: on ? 6 : 3, x: 14)' + A)
P["hidden"] = z(B + '.hidden(on)' + A)
P["rtl list"] = z('HStack(spacing: 4) { for i in (on ? [2, 0, 1] : [0, 1, 2]) key i { Rect().fill(i == 0 ? "#cc6633" : "#33cc66").frame(width: 20 + i * 10, height: 30).transition("slideLeading").animation(0.3) } }.layoutDirection(.rightToLeft)')
PAGES = P

Q = {n: P[n] for n in ("keys mask", "keys mask out", "keys maskRect", "keys corner", "keys in a leaving view")}
M = 'maskWidth: [10.3, 52.6], maskHeight: [10.3, 31.4], maskRadius: [5, 12]'
def k(body, more="", tail=""): return z(f'{body}.keyframes({M}{more}, duration: 0.5, restart: on)' + tail)
C = 'ZStack { Rect().fill("#ffffff").frame(width: 30, height: 20) Text("abc").color("#003399") }.frame(width: 60, height: 40).background("#cc6633").cornerRadius(9).clip()'
Q["m plain"] = k(B); Q["m out"] = k(B, ", maskInvert: true"); Q["m shifted"] = k(B, ", maskX: [0, 7.7], maskY: [0, -3.3]")
Q["m children"] = k(C); Q["m children out"] = k(C, ", maskInvert: true"); Q["m continuous"] = k(B, ', maskCurve: "continuous"'); Q["m continuous out"] = k(B, ', maskCurve: "continuous", maskInvert: true')
Q["m scaled"] = k(B + '.scale(on ? 1.5 : 1)' + A); Q["m turned"] = k(B + '.rotation(20)'); Q["m offset"] = k(B + '.offset(x: 3.4, y: 2.7)'); Q["m see-through"] = k(C + '.opacity(0.5)')
Q["m shadow"] = k(B + '.shadow(radius: 6, y: 3, color: "#ffffff")'); Q["m blend"] = k(B + '.blend("screen")'); Q["m moving child"] = k('ZStack { ' + B + '.offset(x: on ? 10 : -10)' + A + ' }.frame(width: 70, height: 50).background("#003399")')
Q["m in a moving view"] = z('ZStack { ' + B + '.keyframes(' + M + ', duration: 0.5, restart: on) }.offset(x: on ? 20.5 : 0)' + A)
Q["m leaves"] = z('if on { ' + B + '.keyframes(' + M + ', duration: 0.5).transition("|fade/0.3") }')
Q["m in a clip"] = z('ZStack { ' + B + '.keyframes(' + M + ', duration: 0.5, restart: on) }.frame(width: 40, height: 30).cornerRadius(8).clip()')

CARD = '.frame(width: 60, height: 40).background("#cc6633")'
CHILD = 'if !on { Rect().fill("#ffffff").frame(width: 50, height: 36).transition("|fade/0.4") }'
KM = '.keyframes(' + M + ', duration: 0.5)'
Q["n sibling"] = z('ZStack { ' + B + KM + ' Text("B").color("#ffffff").offset(x: 40) }.opacity(0.5)')
Q["n child leaves"] = z('ZStack { ' + CHILD + ' }' + CARD + KM)
Q["n child leaves in the hole"] = z('ZStack { ' + CHILD + ' }' + CARD + KM.replace("duration", "maskInvert: true, duration"))
Q["n row leaves"] = z('ScrollView { List { for i in (on ? [0, 2, 3] : [0, 1, 2, 3]) key i { Rect().fill(i == 1 ? "#ffffff" : "#3366cc").frame(width: 60, height: 14).transition("|fade/0.4") } } }' + CARD + KM)
Q["n glass"] = z('ZStack { Text("abc").color("#ffffff") }.frame(width: 60, height: 40).glass()' + KM)
Q["n opacity inside"] = z('ZStack { ' + B + '.opacity(0.5) Text("abc").color("#ffffff") }.frame(width: 60, height: 40)' + KM)
HM = '.keyframes(maskWidth: [30, 21], maskHeight: [30, 21], maskRadius: [4, 4], duration: 0.5)'
Q["hex sibling"] = 'ZStack { Rect().fill("#ffffff").frame(width: 40, height: 40)' + HM + ' Rect().fill("#ff0000").frame(width: 10, height: 10).offset(x: 15, y: 15) }.frame(width: 40, height: 40).opacity(0.5)\n'
Q["hex leaves"] = 'ZStack { if shown { Rect().fill("#ffffff").frame(width: 40, height: 40).transition("|fade/1/linear") } }.frame(width: 40, height: 40).background("#0000ff")' + HM + '\n'
Q["hex row"] = 'ScrollView { List { for i in (shown ? [0, 1] : [1]) key i { Rect().fill(i == 0 ? "#ffffff" : "#ff0000").frame(width: 40, height: 20).transition("|fade/1/linear") } } }.frame(width: 40, height: 40).background("#0000ff")' + HM + '\n'
PAGES = Q
