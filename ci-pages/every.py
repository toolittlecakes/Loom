import sys
from pathlib import Path
sys.path.insert(0, "rust/runtime-proof")
import check_pixel_exits as exits
one = exits.replay_exit; bad = 0; every = 0
def each(swift, native, name, *rest, **more):
    global bad, every
    every += 1
    try: one(swift, native, name, *rest, **more)
    except Exception as error: bad += 1; print("CHECK case DIFFERS", str(error)[:400], flush=True)
exits.replay_exit = each
exits.check(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
print("CHECK exits", every, "cases,", bad, "differ", flush=True)
