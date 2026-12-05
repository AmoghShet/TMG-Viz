import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.dirname(os.path.abspath(__file__)))
from study import decode, shift_between
clip = sys.argv[1]
g = decode(clip, 320, 180, 'gray').astype(np.float32) / 255
n = len(g); fps = 30.0
cuts = list(np.load('v2/scenes.npz')['cuts'])
dx = np.zeros(n); dy = np.zeros(n); pk = np.zeros(n); zoom = np.zeros(n); qpk = np.zeros(n)
for i in range(n - 1):
    a, b = g[i], g[i + 1]
    y, x, p = shift_between(a, b, 24); dy[i], dx[i], pk[i] = y, x, p
    q = []
    for (ys, xs) in ((slice(0, 90), slice(0, 160)), (slice(0, 90), slice(160, 320)), (slice(90, 180), slice(0, 160)), (slice(90, 180), slice(160, 320))):
        q.append(shift_between(a[ys, xs], b[ys, xs], 16))
    # zoom: quadrant shifts pointing away from the centre, relative to quadrant-centre distance
    div = ((q[1][1] + q[3][1]) / 2 - (q[0][1] + q[2][1]) / 2) / 160 + ((q[2][0] + q[3][0]) / 2 - (q[0][0] + q[1][0]) / 2) / 90
    zoom[i] = div / 2; qpk[i] = np.mean([v[2] for v in q])
sp = np.hypot(dx, dy) / 180 * fps
print('cuts (s):', ' '.join(f'{c / fps:.2f}' for c in cuts))
print('all frames: slide speed median %.3f, 90th %.3f, max %.3f short-sides/s; match peak median %.2f' % (np.median(sp), np.percentile(sp, 90), sp.max(), np.median(pk)))
print('zoom per second: median %.3f, 10th %.3f, 90th %.3f (positive = pushing in)' % (np.median(zoom) * fps, np.percentile(zoom, 10) * fps, np.percentile(zoom, 90) * fps))
print('after each cut: lag  slide(short-sides/s)  match peak  |zoom|/s')
for lag in [1, 2, 3, 5, 8, 12, 18, 25, 35, 45]:
    idx = [c + lag for c in cuts if c + lag < n - 1 and all(not (c < d <= c + lag) for d in cuts)]
    print(f'  +{lag:2d} ({lag / fps:.2f}s) n={len(idx):2d}  slide {np.median(sp[idx]):.3f}  peak {np.median(pk[idx]):.2f}  zoom {np.median(np.abs(zoom[idx])) * fps:.3f}')
# sustained travel inside each scene: net displacement over the scene / scene length, and path straightness
print('per scene: start  len(s)  net slide (short-sides)  path length  net zoom')
b = [0] + cuts + [n - 1]
for s, e in zip(b, b[1:]):
    if e - s < 8: continue
    sl = slice(s + 2, e - 1)
    print(f'  {s / fps:6.2f}  {(e - s) / fps:5.2f}  net ({dx[sl].sum() / 180:+.3f}, {dy[sl].sum() / 180:+.3f})  path {np.hypot(dx[sl], dy[sl]).sum() / 180:.3f}  zoom {zoom[sl].sum():+.3f}')
np.savez('v2/camera.npz', dx=dx, dy=dy, pk=pk, zoom=zoom)
