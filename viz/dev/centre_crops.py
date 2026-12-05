"""Centre crops (9:16 view, 720x720 around the crossing, shown at 360) of A and a C try at its brightest-centre frames,
with V1's brightest-centre frames below. usage: centre_crops.py A.mp4 C.mp4 V1.mp4 OUT.jpg [N]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'refs' / 'motion_study'))
from study import decode

A, C, V, out = sys.argv[1:5]
n = int(sys.argv[5]) if len(sys.argv) > 5 else 4
L = np.array([0.2126, 0.7152, 0.0722], np.float32)


def load(p):
    return decode(p, 1080, 1920, 'rgb24')[:, 600:1320, 180:900]


def hottest(fr, k):
    g = fr[:, 216:504:4, 216:504:4].astype(np.float32) @ L / 255
    a = (g > 0.85).mean((1, 2))
    idx = []
    for i in np.argsort(-a):
        if all(abs(i - j) > 6 for j in idx):
            idx.append(int(i))
        if len(idx) == k:
            break
    return idx


a, c = load(A), load(C)
pick = hottest(c, n)
v = load(V)
vp = hottest(v, n)
s = Image.new('RGB', (370 * n, 370 * 3), (30, 30, 30))
d = ImageDraw.Draw(s)
for i, f in enumerate(pick):
    for j, (fr, lab) in enumerate(((a, 'A'), (c, Path(C).parent.name))):
        s.paste(Image.fromarray(fr[f]).resize((360, 360), Image.LANCZOS), (i * 370, j * 370))
        d.text((i * 370 + 4, j * 370 + 4), f'{lab} f{f}', fill=(255, 255, 0))
for i, f in enumerate(vp):
    s.paste(Image.fromarray(v[f]).resize((360, 360), Image.LANCZOS), (i * 370, 740))
    d.text((i * 370 + 4, 744), f'V1 f{f}', fill=(255, 255, 0))
s.save(out, quality=90)
print(out, pick, vp)
