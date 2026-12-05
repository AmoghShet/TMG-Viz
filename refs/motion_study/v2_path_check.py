"""How does the view travel inside each scene? Speed, straightness of the path and held frames, every frame.
Usage: python v2_path_check.py CLIP START[,START,...]   (scene start times in clip seconds)"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from study import decode, shift_between

clip, starts = sys.argv[1], np.array([float(v) for v in sys.argv[2].split(',')])
H = 360
g = decode(clip, 640, H, 'gray')
n = len(g); fps = 30.0
d = np.zeros((n - 1, 2))
for i in range(n - 1):
    dy, dx, _ = shift_between(g[i].astype(np.float32), g[i + 1].astype(np.float32), 24); d[i] = dy, dx
sp = np.hypot(d[:, 0], d[:, 1])
ends = np.append(starts[1:], n / fps)
rows = []
for a, b in zip(starts, ends):
    i0, i1 = int(round(a * fps)) + 1, int(round(b * fps)) - 1
    s, v = sp[i0:i1], d[i0:i1]
    rows.append((np.median(s) / H * fps, s.max() / H * fps, np.hypot(*v.sum(0)) / max(s.sum(), 1e-9),
                 np.percentile(s, 90) / max(np.percentile(s, 10), 1e-3), (s < 0.08).mean()))
r = np.array(rows)
for name, k, f in (('median speed, short-sides/s', 0, '.3f'), ('peak speed', 1, '.3f'), ('straightness of path (1 = straight)', 2, '.2f'),
                   ('speed 90th / 10th percentile', 3, '.1f'), ('share of frames with no move', 4, '.2f')):
    print(f'{name:38s}', ' '.join(f'{x:{f}}' for x in r[:, k]), f'| median {np.median(r[:, k]):{f}}')
