import sys, numpy as np
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.ndimage import gaussian_filter
from study import probe, size, decode, corr
def run(clip, label, t0=0.0):
    W0, H0, fps, _ = probe(clip); w, h = size(W0, H0, 120)
    g = decode(clip, w, h, 'gray').astype(np.float32) / 255; n = len(g)
    big = np.stack([gaussian_filter(f, 5) for f in g])
    ch = np.array([1 - corr(big[i], big[i + 1]) for i in range(n - 1)])
    ch5 = np.array([1 - corr(big[i], big[i + 5]) for i in range(n - 5)])
    lum = g.mean((1, 2))
    print(f'== {label}: {n} frames. big-shape change to next frame: median {np.median(ch):.4f}, 90th {np.percentile(ch,90):.4f}, 99th {np.percentile(ch,99):.4f}, max {ch.max():.4f}')
    print(f'   big-shape change over 5 frames: median {np.median(ch5):.4f}, 90th {np.percentile(ch5,90):.4f}, max {ch5.max():.4f}')
    thr = 0.05
    idx = np.where(ch > thr)[0]
    runs = []
    for i in idx:
        if runs and i - runs[-1][-1] <= 2: runs[-1].append(i)
        else: runs.append([i])
    print(f'   shifts (next-frame change > {thr}): {len(runs)} in {n/fps:.1f} s')
    for r in runs: print(f'     {t0 + r[0]/fps:7.2f}s  frames {len(r)}  peak {ch[r].max():.3f}  lum {lum[r[0]]:.2f}->{lum[min(r[-1]+1,n-1)]:.2f}')
    return ch
a = sys.argv[1:]
while a: run(a[0], a[1], float(a[2])); a = a[3:]
