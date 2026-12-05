"""Shape checks against a reference: light concentration, core disc, arm taper, hue shares, edge steepness. Every frame.
Usage (from refs/motion_study): python shape_check.py CLIP LABEL [CLIP LABEL ...]"""
import sys, numpy as np
from study import probe, size, decode
from matplotlib.colors import rgb_to_hsv
def run(clip, label):
    W0, H0, fps, _ = probe(clip); w, h = size(W0, H0, 360)
    rgb = decode(clip, w, h, 'rgb24').astype(np.float32) / 255
    g = rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    n = len(g); cy, cx = h // 2, w // 2; short = min(w, h)
    yy, xx = np.mgrid[0:h, 0:w]; r = np.hypot(yy - cy, xx - cx) / short
    tot = g.sum((1, 2))
    print(f'== {label}: {n} frames')
    print('  share of all light within 0.10 / 0.20 / 0.35 short-sides of the centre: ' + ' / '.join(f'{np.median(g[:, r < R].sum(1) / tot):.2f}' for R in (0.10, 0.20, 0.35)))
    prof = [np.median([g[i][(r >= a) & (r < a + 0.05)].mean() for i in range(0, n, 2)]) for a in np.arange(0, 0.5, 0.05)]
    print('  brightness by distance from centre (steps of 0.05 short-sides, centre = 1): ' + ' '.join(f'{p / prof[0]:.2f}' for p in prof))
    # core disc: how round/constant is the saturated blob at the centre
    area = np.array([(g[i][r < 0.08] > 0.85).mean() for i in range(n)])
    print(f'  near-white area inside 0.08 of centre: median {np.median(area):.3f}, 5th-95th pct {np.percentile(area, 5):.3f}-{np.percentile(area, 95):.3f}, frames with none {100 * (area == 0).mean():.0f}%')
    # arm taper: excess of the centre line over its neighbours, by distance from the core
    def taper(line, side):  # line: n x L excess values going outward from the core
        strong = line[:, 3:12].mean(1); keep = strong >= np.percentile(strong, 70)
        m = np.maximum(line[keep].mean(0), 0); m = m / (m[3:8].mean() + 1e-9)
        L = len(m); d = np.arange(L) / short
        half = d[np.argmax(m[8:] < 0.5) + 8] if (m[8:] < 0.5).any() else float('nan')
        fifth = d[np.argmax(m[8:] < 0.2) + 8] if (m[8:] < 0.2).any() else float('nan')
        end = m[-max(4, L // 10):].mean()
        return f'{side}: falls to half by {half:.2f}, to a fifth by {fifth:.2f} short-sides; strength at the far end {end:.2f} of near-core'
    col = g[:, :, cx - 1:cx + 2].mean(2) - 0.5 * (g[:, :, cx - 9:cx - 4].mean(2) + g[:, :, cx + 5:cx + 10].mean(2))
    row = g[:, cy - 1:cy + 2, :].mean(1) - 0.5 * (g[:, cy - 9:cy - 4, :].mean(1) + g[:, cy + 5:cy + 10, :].mean(1))
    print('  arm ' + taper(col[:, cy::-1], 'up')); print('  arm ' + taper(col[:, cy:], 'down'))
    print('  arm ' + taper(row[:, cx::-1], 'left')); print('  arm ' + taper(row[:, cx:], 'right'))
    # colour: share of lit pixels by hue family, and how much it moves
    hsv = rgb_to_hsv(rgb[::2]); lit = (hsv[..., 2] > 0.15) & (hsv[..., 1] > 0.12)
    hue = hsv[..., 0][lit] * 360
    fam = {'red-orange-amber (345-60)': ((hue >= 345) | (hue < 60)), 'yellow-green-cyan (60-200)': (hue >= 60) & (hue < 200), 'blue (200-250)': (hue >= 200) & (hue < 250), 'violet (250-290)': (hue >= 250) & (hue < 290), 'magenta-pink (290-345)': (hue >= 290) & (hue < 345)}
    print('  lit, coloured pixels by hue: ' + ', '.join(f'{k} {100 * v.mean():.0f}%' for k, v in fam.items()))
    per = [np.array([((hsv[i, ..., 0][lit[i]] * 360 >= 345) | (hsv[i, ..., 0][lit[i]] * 360 < 60)).mean() if lit[i].any() else 0 for i in range(len(hsv))])][0]
    print(f'  warm share per frame: median {np.median(per):.2f}, 95th pct {np.percentile(per, 95):.2f}, max {per.max():.2f}')
    blur = np.array([np.abs(np.diff(g[i], axis=1)).mean() + np.abs(np.diff(g[i], axis=0)).mean() for i in range(0, n, 3)]) / g[::3].mean((1, 2))
    from scipy.ndimage import gaussian_filter
    edge = np.array([np.percentile(np.hypot(*np.gradient(gaussian_filter(g[i], 1.0))), 99.5) / (np.percentile(g[i], 99.5) + 1e-6) for i in range(0, n, 3)])
    print(f'  steepest edges (after removing grain-scale noise) relative to peak brightness: median {np.median(edge):.3f}')
if __name__ == '__main__':
    for clip, label in zip(sys.argv[1::2], sys.argv[2::2]): run(clip, label)
