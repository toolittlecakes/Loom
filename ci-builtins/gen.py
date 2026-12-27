import random, struct, sys, os
out = sys.argv[1]; per = int(sys.argv[2]); os.makedirs(out, exist_ok=True)
S = ["", " ", "a", "A", "abc", "ABC", "aXbXc", "X", "b", ",", "a,b,,c", "héllo", "he\u0301llo", "É", "ß", "İ", "ı", "ǆ", "ﬁ", "Σας", "мама", "МАМА", "日本語", "👍", "👍🏽", "👩‍👩‍👧", "🇷🇺🇷", "❤️", "❤", "e\u0301", "\r\n", "a\r\nb\nc\td", " \u00a0x\u2003 ", "0", "7", "-3", "+4", "2.5", ".5", "5.", "1e3", "0x1F", "0x1p3", " 12", "1_000", "nan", "NaN", "inf", "-inf", "infinity", "9007199254740993", "9223372036854775807", "9223372036854775808", "1e400", "true", "%d %s %@ %1$@ %%", "{0} {1} {name}", "%.2f", "\\d+", "[a-c]+", "(a)(b)?", "(", "a|b", "^$", ".", "\\bmama\\b", "#ff0000", "#F00", "#80ff0000", "ff0000", "red", "accent", "text.primary", "rgb(1,2,3)", "#12345", "aGVsbG8=", "aGVsbG8", "aGVsbG9=", "====", "_-8", "{\"a\":1,\"b\":[1,2.5,null,true,\"x\"]}", "[1,2", "[1e400]", "{\"a\":1,\"a\":2}", "\"\\u00e9\\ud83d\\udc4d\"", "\"\\ud800\"", "1.0", "-0", "-0.0", "12345678901234567890", " [1] ", "2024-02-29", "2024-02-29T12:30:45Z", "2024-02-29T12:30:45.123+03:00", "2023-02-29", "yyyy-MM-dd HH:mm", "EEE d MMM", "USD", "EUR", "en", "ru", "UTC", "ctrl+a", "⌘K", "shift+enter", "http://a.b/c?d=e&f=ж", "a b/c", "id", "name", "x"*70, "a\0b", "\u200d", "\ufe0f", "\U0001F3FD"]
I = [0, 1, -1, 2, 3, 5, 7, -7, 10, 31, 32, 33, 63, 64, 65, -64, 100, 255, 256, 999, 1000, 1024, 1500, 10000, 65535, 999999, 1000000, 0x1F44D, 0x1F3FD, 0xD800, 0x10FFFF, 0x110000, 2**31, 2**32, 2**53, 2**53+1, 1700000000, 1700000000000, 2**62, 2**63-1, -2**63]
D = [0.0, -0.0, 0.5, -0.5, 1.0, 1.5, 2.0, 2.5, -1.5, 0.1, 0.005, 0.045, 1.005, 2.675, 0.3333333333333333, 10.0, 99.95, 999.5, 1234.5678, 1e6, 1e15, 2e15, 1e16, 9.2e18, 2.0**53, 2.0**63, 1e21, 1e300, 5e-324, 1e-5, 123456789.125, 1700000000.5, float("inf"), float("-inf"), float("nan")]
r = random.Random(3947)
def rec(d):
    ks = r.choice([["a"], ["id", "name"], ["b", "a", "c"], ["id"], [], ["é", "e\u0301x"], ["text", "bold"], ["id", "n", "v", "flag"]])
    return {k: val(d + 1) for k in ks}
def num():
    k = r.random()
    if k < .5: return r.choice(I)
    if k < .85: return r.choice(D)
    if k < .93: return r.uniform(-1e4, 1e4)
    return r.randrange(-1000, 1000) / 8
def val(d=0):
    k = r.random()
    if k < .06: return None
    if k < .13: return r.random() < .5
    if k < .42: return num()
    if k < .75 or d > 2: return r.choice(S)
    if k < .92:
        m = r.random(); n = r.randrange(0, 7)
        if m < .3: return [r.choice(I) for _ in range(n)]
        if m < .5: return [num() for _ in range(n)]
        if m < .75: return [r.choice(S) for _ in range(n)]
        if m < .88: return [rec(d + 1) for _ in range(n)]
        return [val(d + 1) for _ in range(n)]
    return rec(d)
def enc(v):
    if v is None: return b"\0"
    if v is True or v is False: return bytes([1, v])
    if isinstance(v, int): return b"\2" + struct.pack("<q", v)
    if isinstance(v, float): return b"\3" + struct.pack("<d", v)
    if isinstance(v, str): b = v.encode(); return b"\4" + struct.pack("<I", len(b)) + b
    if isinstance(v, list): return b"\5" + struct.pack("<I", len(v)) + b"".join(map(enc, v))
    return b"\6" + struct.pack("<I", len(v)) + b"".join(enc(k)[1:] + enc(x) for k, x in v.items())
A = ["\u00e9", "e\u0301", "e", "\u00e9x", "e\u0301x", "ex", "z", "a", "\u0439", "\u0438\u0306", "\u212b", "\u00c5", "A\u030a", "K", "\u212a", ";", "\u037e", "q\u0307\u0323", "q\u0323\u0307", "\uac01", "\uac00", "\u1100\u1161", "\u1100\u1161\u11a8", "\u304c", "\u304b", "\u304b\u3099", "\u30ab\u3099\u30a4\u30c8\u3099", "\u30ab", "\u0e19\u0e49\u0e33", "\u09ac\u09be\u0982\u09b2\u09be", "\u0ba4\u0bae\u0bbf\u0bb4\u0bcd", "\u0915\u094d\u0937", "\u0645\u064e\u0631", "\U0001f1f7\U0001f1fa", "\U0001f1ee", "\U0001f469\u200d\U0001f467", "\u200d", "\u06001", "a\u0301", "\u00e1", "abc", "ABC", "", "10", "9"]
def near(v):
    k = r.random()
    if isinstance(v, str): import unicodedata as u; return u.normalize(r.choice(["NFC", "NFD"]), v)
    if isinstance(v, bool) or v is None: return v
    if isinstance(v, int) and k < .5: return float(v)
    if isinstance(v, float) and k < .5 and v == v and abs(v) < 9e18 and v == int(v): return int(v)
    if isinstance(v, list): return [near(x) if r.random() < .5 else x for x in v]
    if isinstance(v, dict): return {near(a) if r.random() < .5 else a: near(b) for a, b in v.items()}
    return v
def item():
    k = r.random()
    if k < .35: return r.choice(A)
    if k < .55: return r.choice(I)
    if k < .75: return r.choice(D)
    if k < .8: return None
    if k < .85: return r.random() < .5
    if k < .93: return [item() for _ in range(r.randrange(3))]
    return {r.choice(A): item() for _ in range(r.randrange(4))}
def keyrec(): return {k: item() for k in r.sample(["name", "id"] + A[:12], r.randrange(1, 5))}
def many():
    n = r.choice([0, 1, 2, 3, 5, 8, 12, 20, 40, 70, 130, 400]); m = r.random()
    if m < .25: return [r.choice(A) for _ in range(n)]
    if m < .4: return [r.choice(I + D) for _ in range(n)]
    if m < .5: return [r.choice(I) for _ in range(n)]
    if m < .7: return [keyrec() for _ in range(n)]
    o = [item() for _ in range(n)]
    return o + [near(x) for x in o[:10]]
def keys(): return {"".join(r.choice("abABzZ0129_-,;:!?.'\"()[]{}@*/\\&#%`^+<=>|~$ ") for _ in range(r.randrange(4))): r.randrange(9) for _ in range(r.randrange(2, 7))}
def address():
    t = "".join(r.choice(":/[]%;?#@" if r.random() < .5 else "".join(map(chr, range(128))) + "\u00e9\u0301\u0439\u4e2d\U0001f44d") for _ in range(r.randrange(9)))
    if r.random() < .2: t = "[" + t + "]"
    return [t] + r.choice([[], [None], ["path"], ["segment"], ["query"], ["fragment"], ["host"], ["host"], ["unreserved"], ["Path"], [""], [1]])
def clean(v):
    import unicodedata as u
    if isinstance(v, list): return [clean(x) for x in v]
    if not isinstance(v, dict): return v
    nfc = lambda t: u.normalize("NFC", t)
    kept = {}
    for k, x in v.items():
        if not any(p != q and q.startswith(p) and len(a.encode()) >= len(b.encode()) for o in kept for a, b in ((k, o), (o, k)) for p, q in [(nfc(a), nfc(b))]): kept[k] = clean(x)
    return kept
def inside():
    t = "".join(r.choice(A + [" "]) for _ in range(r.randrange(1, 8))); i = r.randrange(len(t) + 1); p = t[i:i + r.randrange(1, 5)]
    return [near(t) if r.random() < .5 else t, near(p) if r.random() < .5 else p]
def related():
    k = r.random()
    if k < .1: return inside()
    k = (k - .1) / .9
    if k < .15: return [many()]
    if k < .35: return [many(), r.choice(["name", "id", "upper", "lower", "count", "key", "value", "\u00e9", "e\u0301"])]
    if k < .5: return [keyrec(), r.choice(["name", "key", "value"] + A[:12])]
    if k < .6: v = many(); return [v, near(r.choice(v)) if v else None]
    if k < .7: v = many(); return [v, "name", near(item())]
    if k < .85: v = item(); return [v, near(v)] + ([item()] if r.random() < .3 else [])
    return [item() for _ in range(r.randrange(1, 4))]
for op in range(126):
    r = random.Random(op)
    with open(f"{out}/{op}.cases", "wb") as f:
        for i in range(per if op not in (32, 33) else per // 6):
            n = r.choice([1, 1, 1, 2, 2, 2, 2, 3, 3, 4, 0]) if op < 113 else 1
            f.write(bytes([n]) + b"".join(enc(val()) for _ in range(n)))
        for i in range(per if op not in (32, 33) else per // 6):
            v = [keys()] if op == 63 and r.random() < .5 else address() if op == 108 else related() if op < 113 else [r.choice([many, many, many, keyrec])()]
            v = clean(v); f.write(bytes([len(v)]) + b"".join(map(enc, v)))
