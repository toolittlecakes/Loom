import sys, collections
d = sys.argv[1]
names = "+ - * / % == != < <= > >= && || ?? negation abs round floor ceil sin cos tan atan2 pow sqrt".split()
import struct
show = lambda b: (b[0], struct.unpack("<" + "QQqdQQ"[b[0]], b[1:])[0])
data, swift = open(d + "/cases", "rb").read(), open(d + "/swift", "rb").read()
for who in ("base-compiler", "patch-compiler", "base-runtime", "patch-runtime"):
    got = open(f"{d}/{who}", "rb").read()
    bad, sample = collections.Counter(), {}
    for i in range(len(data) // 19):
        c = data[i * 19:i * 19 + 19]
        if c[0] == 14 and who == "base-runtime": continue
        if swift[i * 9:i * 9 + 9] != got[i * 9:i * 9 + 9]:
            n = names[c[0]]; bad[n] += 1
            sample.setdefault(n, []).append((show(c[1:10]), show(c[10:]), "swift", show(swift[i * 9:i * 9 + 9]), "rust", show(got[i * 9:i * 9 + 9])))
    print("ANSWERS", d.split("/")[-1], who, len(data) // 19, len(got) // 9, "differ", dict(bad))
    for n, s in sample.items():
        for x in s[:3]: print("   ", n, x)
