"""Is the picture inside a 30 fps file really made at a lower rate? Looks for repeated frames on every frame."""
import sys
import numpy as np
from study import probe, size, decode

for clip, label in zip(sys.argv[1::2], sys.argv[2::2]):
    W0, H0, fps, _ = probe(clip)
    w, h = size(W0, H0, 360)
    g = decode(clip, w, h, 'gray').astype(np.float32) / 255
    n = len(g)
    d = np.array([np.abs(g[i + 1] - g[i]).mean() for i in range(n - 1)])
    lit = np.array([g[i].mean() for i in range(n - 1)])
    rel = d / (lit + 0.01)
    med = np.median(rel)
    rep = rel < 0.15 * med
    x = rel - rel.mean()
    ac = np.correlate(x, x, 'full')[len(x) - 1:]; ac /= ac[0]
    print(f'{label}: {n} frames at {fps:g} fps; change to next frame (relative) median {med:.4f}, smallest {rel.min():.4f}, 1st pct {np.percentile(rel, 1):.4f}')
    print(f'   frames that repeat the one before (change under 15% of typical): {rep.sum()} of {n - 1} ({100 * rep.mean():.1f}%)')
    print('   expected if made at 24 fps: 20% repeats, one in every 5;  15 fps: 50%, every other;  12 fps: 60%;  true 30 fps: about 0%')
    print('   repeat pattern strength at lag 2/4/5/10 frames:', ' '.join(f'{ac[k]:+.2f}' for k in (2, 4, 5, 10)))
    runs = np.diff(np.flatnonzero(np.r_[True, rep, True])) - 1
    if rep.any():
        idx = np.flatnonzero(rep)
        print('   where (s):', ' '.join(f'{i / fps:.2f}' for i in idx[:25]), '...' if len(idx) > 25 else '')
