"""Does the big shape of the picture move? Fine detail is blurred away first, so grain and hatch don't count. Every frame.
Usage (from refs/motion_study): python coarse_check.py CLIP LABEL [STEP] [CLIP LABEL STEP ...]   STEP=2 reads a 60 fps clip as 30."""
import sys
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.signal import find_peaks
from study import probe, size, decode, corr

def run(clip, label, step=1):
    W0, H0, fps, _ = probe(clip); w, h = size(W0, H0, 120)
    g = decode(clip, w, h, 'gray')[::step].astype(np.float32) / 255
    fps = fps / step; n = len(g)
    big = np.stack([gaussian_filter(f, 5) for f in g])          # shapes larger than about 4% of the short side
    mid = np.stack([gaussian_filter(f, 2) - gaussian_filter(f, 5) for f in g])
    print(f'== {label}: {n} frames at {fps:g} fps')
    for name, a in (('big shapes', big), ('mid-size detail', mid)):
        keep = ' '.join(f'{d / fps:.1f}s:{np.median([corr(a[i], a[i + d]) for i in range(0, n - d, 2)]):.2f}' for d in (3, 6, 15, 30, 60) if d < n)
        ch = np.array([1 - corr(a[i], a[i + 1]) for i in range(n - 1)])
        pk, _ = find_peaks(ch, prominence=0.5 * np.median(ch) + 1e-4)
        print(f'  {name}: still the same after {keep}')
        print(f'  {name}: change per frame calm (10th pct) {np.percentile(ch, 10):.4f}, busy (90th pct) {np.percentile(ch, 90):.4f}, jumps per second {len(pk) / (n / fps):.1f}')
    lum = g.mean((1, 2)); fast = lum - np.convolve(lum, np.ones(15) / 15, 'same')
    print(f'  brightness: variation {lum.std() / lum.mean():.2f}; fast swing (5th-95th pct of the part quicker than 0.5 s) {(np.percentile(fast[8:-8], 95) - np.percentile(fast[8:-8], 5)) / lum.mean():.2f} of the average')
    yy, xx = np.mgrid[0:h, 0:w]
    cy = np.array([(f * yy).sum() / f.sum() for f in big]) / min(w, h); cx = np.array([(f * xx).sum() / f.sum() for f in big]) / min(w, h)
    print(f'  centre of light wanders: std {np.hypot(cx.std(), cy.std()):.3f} short-sides; flat bright area (pixels above 0.6 that are smooth): {np.mean([(f > 0.6).mean() for f in big]) * 100:.1f}% of the frame')

if __name__ == '__main__':
    a = sys.argv[1:]
    while a:
        step = int(a[2]) if len(a) > 2 and a[2].isdigit() else 1
        run(a[0], a[1], step); a = a[3:] if len(a) > 2 and a[2].isdigit() else a[2:]
