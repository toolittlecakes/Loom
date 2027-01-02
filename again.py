# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys
from pathlib import Path
from PIL import Image, ImageChops
r=Path(sys.argv[1])
def d(a,b):
    a,b=(Image.open(x).convert("RGB") for x in (a,b)); x,y,z=ImageChops.difference(a,b).split(); m=ImageChops.lighter(ImageChops.lighter(x,y),z).point(lambda v:255*(v>24))
    return m.histogram()[255],m.getbbox()
for p in sorted((r/"before-0").glob("*.png")):
    q=[r/s/p.name for s in("before-0","before-1","after-0","after-1")]
    if not all(f.exists() for f in q): print("LACKS",p.name); continue
    print(p.name,"bb",d(q[0],q[1]),"aa",d(q[2],q[3]),"ba",d(q[0],q[2]),d(q[1],q[3]))
