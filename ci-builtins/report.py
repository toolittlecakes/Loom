import sys, struct, collections, re
d = sys.argv[1]
def dec(b, a):
    k = b[a]; a += 1
    if k == 0: return None, a
    if k == 1: return bool(b[a]), a + 1
    if k == 2: return struct.unpack_from("<q", b, a)[0], a + 8
    if k == 3: return struct.unpack_from("<d", b, a)[0], a + 8
    n = struct.unpack_from("<I", b, a)[0]; a += 4
    if k == 4: return b[a:a + n].decode(), a + n
    if k == 5:
        o = []
        for _ in range(n): v, a = dec(b, a); o.append(v)
        return o, a
    o = {}
    for _ in range(n):
        m = struct.unpack_from("<I", b, a)[0]; a += 4; key = b[a:a + m].decode(); a += m; o[key], a = dec(b, a)
    return o, a
nice = lambda s: re.sub(r"D([0-9a-f]+)\b", lambda m: "D" + repr(struct.unpack(">d", bytes.fromhex(m[1].zfill(16)))[0]), re.sub(r"S((?:[0-9a-f]{2})*)", lambda m: repr(bytes.fromhex(m[1]).decode(errors="replace")), s))[:160]
TOTAL = {}
for op in range(126):
    b = open(f"{d}/{op}.cases", "rb").read(); cases = []; a = 0
    while a < len(b):
        n = b[a]; a += 1; v = []
        for _ in range(n): x, a = dec(b, a); v.append(x)
        cases.append(v)
    def load(w):
        try: return open(f"{d}/{op}.{w}").read().split("\n")[:-1]
        except FileNotFoundError: return []
    s = load("swift")
    if len(s) != len(cases) + 1: print(f"BUILTIN {op} swift stopped after {len(s)}"); continue
    for w in ("compiler", "runtime")[:2 if op < 113 else 1]:
        g = load(w)
        if len(g) != len(s): print(f"BUILTIN {op} {s[0]} {w} has {len(g)} lines"); continue
        e = collections.Counter(x for x in g if x.startswith(("E", "PANIC", "?")))
        bad = [i for i in range(1, len(s)) if s[i] != g[i] and not g[i].startswith("E")]
        TOTAL[w] = TOTAL.get(w, 0) + len(bad)
        if bad or e: print(f"BUILTIN {op} {s[0]} ({g[0]}) {w}: {len(bad)} of {len(cases)} differ, errors {dict(e.most_common(3))}")
        for i in sorted(bad, key=lambda i: len(repr(cases[i - 1])))[:7]: print(f"     {str(cases[i - 1])[:150]}  swift {nice(s[i])}  rust {nice(g[i])}")

print("BUILTIN totals", TOTAL)
