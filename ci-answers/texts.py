import itertools, struct, sys
n = lambda k, f, v: bytes([k]) + struct.pack(f, v)
plain = [bytes(9), n(1, "<Q", 1), n(1, "<Q", 0)] + [n(2, "<q", i) for i in (0, 1, -3, 9007199254740993, -2**63)] + [n(3, "<d", d) for d in (0.0, 2.0, 2.5, -1.5, float("nan"), 9007199254740992.0)]
odd = [n(4, "<Q", i) for i in range(8)] + [n(5, "<Q", 0)]
with open(sys.argv[1], "wb") as f:
    for op in range(25):
        for a, b in itertools.product(plain + odd, repeat=2):
            if a in odd or b in odd: f.write(bytes([op]) + a + b)
