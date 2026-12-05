"""Motion metric (ref_metrics definition, 30 fps, 160 px wide, 9:16 view) for the active look over a short span,
with optional overrides. usage: motion_probe.py T SECONDS [--set key=val ...] [--height 540]"""
import argparse, sys
from pathlib import Path
import numpy as np
import moderngl
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import params as P
import render as R
import compare as C
from engine import Engine

ap = argparse.ArgumentParser()
ap.add_argument('T', type=float); ap.add_argument('seconds', type=float)
ap.add_argument('--set', action='append', default=[]); ap.add_argument('--height', type=int, default=540)
a = ap.parse_args()
s = P.load_settings(P.ROOT / 'viz' / 'timeline.toml')
look = s['looks'][s['look']['active']]
for kv in a.set:
    k, v = kv.split('=')
    d = look
    for part in k.split('.')[:-1]:
        d = d[part]
    d[k.split('.')[-1]] = float(v)
prm = P.Params(s)
ctx = moderngl.create_standalone_context(require=410)
W, H = R.frame_size(s, a.height)
e = Engine(ctx, s, W, H)
n = e.points_for(s['quality']['final']['points_per_pixel'])
L = []
for i in range(int(a.seconds * 30)):
    g = round(a.T * 60) + 2 * i
    e.render(prm.frame_for_index(g, 60), n)
    im = Image.fromarray(R.to_u8(R.portrait(e.read(), s))).resize((160, 284), Image.BILINEAR)
    L.append((np.asarray(im, np.float32) / 255) @ C.LUMA)
d = np.abs(np.diff(np.stack(L), axis=0)).mean((1, 2))
print(f'motion mean {d.mean():.4f} median {np.median(d):.4f}  ({" ".join(a.set)})')
