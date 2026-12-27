import json, os, struct, sys, zlib
from pathlib import Path
sys.path.insert(0, "rust/runtime-proof")
import pixels
keep = Path(os.environ["WIDE_FRAMES"]); keep.mkdir(parents=True, exist_ok=True)
def png(path, w, h, data):
    chunk = lambda kind, body: struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
    rows = b"".join(b"\0" + data[y * w * 4:(y + 1) * w * 4] for y in range(h))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))
def compare(left, right, steps, scale, sizes, signature=b"LPX1"):
    found = []; varied = 0; unbound = set(); tag = f"{os.getpid()}-{id(left)}"
    for step in range(steps):
        frames = []; absents = []
        for side, stream in (("Swift", left), ("Rust", right)):
            absent, header = pixels.frame_header(stream, side, step)
            w, h = pixels.dimensions(header, signature, step, scale, side)
            absents.append(absent); frames.append((w, h, pixels.read(stream, w * h * 4, side, step)))
        unbound.update(absents[0])
        if absents[0] != absents[1]:
            found.append(dict(step=step, slots=[dict(absents[0] - absents[1]), dict(absents[1] - absents[0])]))
        (w, h, a), (rw, rh, b) = frames
        if scale == 1: sizes.append((w, h))
        varied += a.count(a[:4]) != w * h
        if (w, h) != (rw, rh): found.append(dict(step=step, sizes=[[w, h], [rw, rh]])); continue
        if a == b: continue
        x = memoryview(a).cast("I"); y = memoryview(b).cast("I")
        bad = [i for i in range(w * h) if x[i] != y[i]]
        level = max(abs(a[4 * i + c] - b[4 * i + c]) for i in bad for c in range(4))
        xs = [i % w for i in bad]; p = bad[0]
        found.append(dict(step=step, pixels=len(bad), level=level, box=[min(xs), bad[0] // w, max(xs), bad[-1] // w], at=[p % w, p // w], swift=list(a[4 * p:4 * p + 4]), rust=list(b[4 * p:4 * p + 4])))
        if len(found) <= 6 or len(found) % 25 == 0:
            for side, data in (("swift", a), ("rust", b)): png(keep / f"{tag}-{scale}x-{step}-{side}.png", w, h, data)
    if left.read(1) or right.read(1): raise ValueError("extra pixel frames")
    if found: return dict(status="different", step=found[0]["step"], tag=tag, count=len(found), total=sum(f.get("pixels", 0) for f in found), steps=[f["step"] for f in found], first=found[:12])
    result = dict(status="equal", steps=steps, nonuniformFrames=varied)
    if unbound: result["unboundMedia"] = sorted(unbound)
    return result
pixels.compare = compare
pixels.main()
