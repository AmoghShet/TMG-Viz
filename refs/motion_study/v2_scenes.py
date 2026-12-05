"""V2 only: where the picture cuts, what happens after each cut, and how both sit against the music."""
import subprocess, sys
import numpy as np
from scipy.signal import find_peaks
from study import probe, decode, corr, shift_between

clip = sys.argv[1]
info = probe(clip)
fps = 30.0
g = decode(clip, 320, 180, 'gray').astype(np.float32) / 255
n = len(g)
t = np.arange(n) / fps
s = np.load('v2/series.npz')
change, lum = s['change'], s['lum']

rise = np.diff(change, prepend=change[0])
cuts = [i for i in range(2, n - 2) if rise[i] > 0.22 and change[i] > 0.3]
cuts = [c for k, c in enumerate(cuts) if k == 0 or c - cuts[k - 1] > 6]
print('cuts (s):', ' '.join(f'{t[c]:.2f}' for c in cuts))
print('gaps (s):', ' '.join(f'{(b - a) / fps:.2f}' for a, b in zip(cuts, cuts[1:])))

# coarse movement: blur away fine detail, normalise brightness, then measure frame-to-frame slide and leftover change
from scipy.ndimage import gaussian_filter
lo = np.stack([gaussian_filter(f, 3)[::4, ::4] for f in g])
coarse = np.array([1 - corr(lo[i], lo[i + 1]) for i in range(n - 1)] + [0])
speed = np.zeros(n)
for i in range(n - 1):
    dy, dx, pk = shift_between(g[i], g[i + 1], 24)
    speed[i] = np.hypot(dy, dx) / 180 * fps
print('\nafter each cut: frames  fine-change  coarse-change  whole-frame slide (short-sides/s)')
for lag in [0, 1, 2, 3, 5, 8, 12, 18, 25, 35, 45]:
    idx = [c + lag for c in cuts if c + lag < n - 1 and all(not (c < d <= c + lag) for d in cuts)]
    print(f'  +{lag:2d} ({lag / fps:.2f}s) n={len(idx):2d}  fine {np.median(change[idx]):.3f}  coarse {np.median(coarse[idx]):.3f}  slide {np.median(speed[idx]):.3f}')

# music
sr = 22050
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', clip, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                     capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.float32)
hop = 147  # 150 Hz
env = np.sqrt(np.array([np.mean(a[i:i + 2 * hop] ** 2) for i in range(0, len(a) - 2 * hop, hop)]))
er = sr / hop
on = np.maximum(np.diff(env, prepend=env[0]), 0)
def ac(x, lo_s, hi_s, rate):
    x = x - x.mean()
    full = np.correlate(x, x, 'full')[len(x) - 1:]
    full /= full[0]
    lo_i, hi_i = int(lo_s * rate), int(hi_s * rate)
    pk, _ = find_peaks(full[lo_i:hi_i])
    pk = pk + lo_i
    best = sorted(pk, key=lambda i: -full[i])[:5]
    return [(i / rate, full[i]) for i in best]
print('\nloudness envelope repeats (s, r):', ' '.join(f'{p:.3f}/{r:.2f}' for p, r in ac(env, 0.1, 2.5, er)))
print('loudness rises repeat (s, r):   ', ' '.join(f'{p:.3f}/{r:.2f}' for p, r in ac(on, 0.1, 2.5, er)))
print('picture brightness repeats (s, r):', ' '.join(f'{p:.3f}/{r:.2f}' for p, r in ac(lum, 0.1, 2.5, fps)))

# is the cut grid a multiple of the pulse? test candidate pulses
ct = np.array([t[c] for c in cuts])
print('\ncut times against a steady pulse (best offset; share of cuts within 1 frame of the grid):')
for p in np.arange(0.18, 0.56, 0.0025):
    ph = (ct % p) / p
    v = np.abs(np.exp(2j * np.pi * ph).mean())
    if v > 0.55:
        off = np.angle(np.exp(2j * np.pi * ph).mean()) / (2 * np.pi) * p
        d = np.abs(((ct - off + p / 2) % p) - p / 2)
        print(f'  pulse {p:.4f}s ({60 / p:.1f}/min) strength {v:.2f} within 1 frame {np.mean(d < 0.034):.2f}')

# brightness vs loudness at fine lags, and pump depth per second
env_f = np.interp(t, np.arange(len(env)) / er, env)
for lag in range(-4, 7):
    x = lum[max(lag, 0):n + min(lag, 0)]; y = env_f[max(-lag, 0):n - max(lag, 0)]
    print(f'  brightness later than loudness by {lag * 1000 / fps:+5.0f} ms: r={corr(x, y):+.2f}', end='\n' if lag % 3 == 2 else '')
print()
# high-passed (fast part only)
from scipy.ndimage import uniform_filter1d
lf, ef = lum - uniform_filter1d(lum, 15), env_f - uniform_filter1d(env_f, 15)
best = max(range(-4, 7), key=lambda L: corr(lf[max(L, 0):n + min(L, 0)], ef[max(-L, 0):n - max(L, 0)]))
print(f'fast part only (slower than 0.5 s removed): best r={corr(lf[max(best, 0):n + min(best, 0)], ef[max(-best, 0):n - max(best, 0)]):+.2f} with brightness {best * 1000 / fps:+.0f} ms after loudness')
np.savez('v2/scenes.npz', cuts=np.array(cuts), coarse=coarse, speed=speed, env=env_f)
