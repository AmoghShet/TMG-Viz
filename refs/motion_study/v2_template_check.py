"""Is every scene playing the same move? Slide speed and brightness against time since the scene began, every frame.
Usage: python v2_template_check.py CLIP START[,START,...]   (scene start times in clip seconds; one value = a fixed scene length)"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from study import decode, shift_between

clip, arg = sys.argv[1], [float(v) for v in sys.argv[2].split(',')]
g = decode(clip, 320, 180, 'gray').astype(np.float32) / 255
n = len(g); fps = 30.0; t = np.arange(n) / fps
starts = np.arange(0, n / fps, arg[0]) if len(arg) == 1 else np.array(arg)
sc = np.searchsorted(starts, t, side='right') - 1
age = t - starts[sc]
sp = np.zeros(n)
for i in range(n - 1):
    dy, dx, _ = shift_between(g[i], g[i + 1], 24); sp[i] = np.hypot(dy, dx) / 180 * fps
lum = g.mean((1, 2)); rel = lum / np.array([lum[sc == s].mean() for s in sc])
gaps = np.diff(np.append(starts, n / fps))
print(f'{len(starts)} scenes; lengths (s): ' + ' '.join(f'{v:.2f}' for v in gaps))
print('time since scene began   slide speed, short-sides/s (median; 10th-90th)   brightness / scene mean (median; 10th-90th)')
for a in np.arange(0, min(gaps.max(), 2.4), 0.2):
    m = (age >= a) & (age < a + 0.2)
    if m.sum() < 6: continue
    print(f'  {a:.1f}-{a + 0.2:.1f}s   {np.median(sp[m]):.3f}  ({np.percentile(sp[m], 10):.3f}-{np.percentile(sp[m], 90):.3f})   {np.median(rel[m]):.2f}  ({np.percentile(rel[m], 10):.2f}-{np.percentile(rel[m], 90):.2f})')
print('A template shows as a narrow band that falls the same way in every row. The reference has none: its view is still within a scene.')
