"""Phase 0 checks: detected features vs TMG_analysis.md, tempo grid-fit evidence, zoomed plots.

usage: phase0_checks.py SONG.wav features.npz OUT_DIR
"""
import sys
from pathlib import Path
import numpy as np
import scipy.signal as ss

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import analyze as A
import params as P

SILENCE_DB, SILENCE_MIN_S = -50.0, 0.05  # phase 0 values

song, npz, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
f = dict(np.load(npz))
R = int(f['feat_rate'])
f['silence'] = P.silence_intervals(f['level_fast'], R, SILENCE_DB, SILENCE_MIN_S)
x, sr = A.load(song)
mid = x.mean(1).astype(np.float64)
side = ((x[:, 0] - x[:, 1]) / 2).astype(np.float64)
hop = sr // R
n = len(f['t'])
mm = lambda v: f'{int(v // 60)}:{v % 60:04.1f}'


def head(s):
    print(f'\n=== {s} ===')


head('Silences: threshold sensitivity (10 ms RMS, min 50 ms)')
fast_db = 20 * np.log10(f['level_fast'] + 1e-12)
for thr in (-40, -50, -60, -70):
    iv = P.silence_intervals(f['level_fast'], R, thr, SILENCE_MIN_S)
    print(f'{thr} dBFS: {len(iv)} ->', ', '.join(f'{mm(a)}+{(b - a) * 1000:.0f}ms' for a, b in iv))
head(f'Silences ({SILENCE_DB} dBFS): start, end, duration, floor')
for a, b in f['silence']:
    i0, i1 = int(a * R), int(b * R)
    print(f'{mm(a)} - {mm(b)}  {(b - a) * 1000:5.0f} ms  floor {fast_db[i0:i1].min():6.1f} dBFS')
head('Claimed dropouts (TMG_analysis.md) vs detected')
for lo, hi, label in [(13, 16, '~0:14'), (23, 26, '~0:24'), (26, 31, '0:26-0:31 (not in doc)'), (114, 125, '1:55-2:04')]:
    hit = [(a, b) for a, b in f['silence'] if lo <= a < hi]
    print(f'{label:24s}:', ', '.join(f'{mm(a)}+{(b - a) * 1000:.0f}ms' for a, b in hit) or 'none')

head('Section boundaries: TMG_analysis.md vs nearest detected (prominence)')
st, sp = f['section_t'], f['section_p']
for d in A.DOC_BOUNDARIES_S:
    i = np.argmin(np.abs(st - d))
    print(f'doc {mm(d)}  -> detected {mm(st[i])} ({st[i] - d:+.1f} s, prominence {sp[i]:.2f})')
print('all detected, by prominence:', ', '.join(f'{mm(t)} {p:.2f}' for t, p in sorted(zip(st, sp), key=lambda z: -z[1])))
gaps = np.diff(st)
print(f'detected boundary spacing: median {np.median(gaps):.2f} s, IQR {np.percentile(gaps, 25):.2f}-{np.percentile(gaps, 75):.2f} s')

head('Chord changes 2:00-3:35 (bass chroma novelty)')
ct, cs, cr = f['chord_t'], f['chord_s'], f['chord_root']
sel = (ct >= 120) & (ct < 215)
print(', '.join(f'{mm(t)} {A.PITCH[r]} ({s:.2f})' for t, s, r in zip(ct[sel], cs[sel], cr[sel])))
bd = ct[(ct >= 125) & (ct < 170)]
d = np.diff(bd)
print(f'breakdown 2:05-2:50: {len(bd)} changes, intervals median {np.median(d):.3f} s, mean {d.mean():.3f} s, '
      f'span fit {(bd[-1] - bd[0]) / (len(bd) - 1):.3f} s/step')
for bpm in (120, 132):
    print(f'  8 beats at {bpm} BPM = {8 * 60 / bpm:.3f} s')
cl = ct[(ct >= 165) & (ct < 212)]
print(f'climax 2:45-3:32: {len(cl)} changes at', ', '.join(mm(t) for t in cl))

head('Breakdown centroid sweep: doc 8 s windows vs ours (same window starts)')
W = 344 * 512 / 22050
doc_c = {16: 224, 17: 551, 18: 809, 19: 1124, 20: 1298}
for k, v in doc_c.items():
    a, b = int(k * W * R), int((k + 1) * W * R)
    print(f'{mm(k * W)}  doc {v:5d} Hz   ours mean {f["brightness"][a:b].mean():6.0f} Hz')

head('Width: doc side/mid energy per 8 s window vs ours (energy-weighted, and median of unsmoothed per-sample ratio)')
me = A.window_rms(mid, sr, hop, n, A.WIDTH_WIN_S) ** 2
se = A.window_rms(side, sr, hop, n, A.WIDTH_WIN_S) ** 2
for k, v in {0: 0.01, 4: 0.03, 6: 0.15, 8: 0.14, 9: 0.30, 10: 0.26, 11: 0.12, 12: 0.10, 16: 0.37, 20: 0.11, 27: 0.07}.items():
    a, b = int(k * W * R), int((k + 1) * W * R)
    print(f'{mm(k * W)}  doc {v:.2f}   ours energy-weighted {se[a:b].sum() / me[a:b].sum():.2f}   '
          f'median per-sample {np.median(f["width"][a:b]):.2f}   99th pct {np.percentile(f["width"][a:b], 99):.2f}')

head('Riser around 2:00: noisiness and air')
for a0 in range(112, 132, 2):
    a, b = a0 * R, (a0 + 2) * R
    print(f'{mm(a0)}-{mm(a0 + 2)}  noisiness median {np.median(f["noisiness"][a:b]):.4f}  '
          f'air {20 * np.log10(f["air"][a:b].mean() + 1e-9):6.1f} dBFS  brightness {np.median(f["brightness"][a:b]):5.0f} Hz')

head('Tempo: phase coherence of hits against a beat grid')
ht, hs = f['hits_t'], f['hits_s']


def coherence(t, w, bpm):
    ph = 2 * np.pi * t * bpm / 60
    z = (w * np.exp(1j * ph)).sum() / w.sum()
    return np.abs(z), np.angle(z)


bpms = np.arange(100, 160.001, 0.01)
for label, m in [('whole track', np.ones_like(ht, bool)), ('excluding breakdown 2:07-2:47', (ht < 127) | (ht > 167))]:
    Rv = np.array([coherence(ht[m], hs[m], b)[0] for b in bpms])
    pk, _ = ss.find_peaks(Rv, distance=50)
    top = pk[np.argsort(Rv[pk])[::-1][:5]]
    print(f'{label}: {m.sum()} hits. top peaks:', ', '.join(f'{bpms[i]:.2f} BPM R={Rv[i]:.3f}' for i in top))
    for b in (120.0, 130.6, 132.0):
        print(f'   R at {b:.1f} BPM = {coherence(ht[m], hs[m], b)[0]:.3f}')
    if label == 'whole track':
        best = bpms[np.argmax(Rv)]
print('(R = weighted mean resultant length of hit phases on the grid: 1 = every hit on a beat line, ~0 = unrelated)')
print('(R per window below uses 16 s windows; a free phase per window, which favours any tempo locally)')
win = 16
print(f'window   n  best BPM(110-150)  R@best  R@{best:.2f}  R@120   phase@{best:.2f}(deg)')
local = np.arange(110, 150.001, 0.05)
for w0 in range(0, 248, win):
    m = (ht >= w0) & (ht < w0 + win)
    if m.sum() < 8:
        print(f'{mm(w0)}  {m.sum():3d}  too few hits')
        continue
    Rl = np.array([coherence(ht[m], hs[m], b)[0] for b in local])
    rb, pb = coherence(ht[m], hs[m], best)
    print(f'{mm(w0)}  {m.sum():3d}  {local[np.argmax(Rl)]:8.2f}         {Rl.max():.3f}   {rb:.3f}    '
          f'{coherence(ht[m], hs[m], 120)[0]:.3f}   {np.degrees(pb):7.1f}')

head(f'Tempo: hit offsets from a single fixed grid ({best:.2f} BPM, one phase for the whole track) vs 120 BPM')
for bpm in (best, 120.0):
    P = 60 / bpm
    _, ph = coherence(ht, hs, bpm)
    off = (ht - ph / (2 * np.pi) * P + P / 2) % P - P / 2
    strong = hs >= np.percentile(hs, 70)
    print(f'{bpm:.2f} BPM: |offset| median {np.median(np.abs(off)) * 1000:.0f} ms (all hits), '
          f'{np.median(np.abs(off[strong])) * 1000:.0f} ms (strongest 30%); uniform random would give {P / 4 * 1000:.0f} ms')

head('Tempo: onset-envelope autocorrelation at bar-scale lags')
o = f['onset'] - f['onset'].mean()
ac = np.correlate(o[:R * 120], o[:R * 120], 'full')[R * 120 - 1:] / np.arange(R * 120, 0, -1)
for beats in (4, 8, 16):
    for bpm in (120.0, best):
        lag = beats * 60 / bpm
        print(f'{beats:2d} beats @ {bpm:6.2f} BPM = lag {lag:.3f} s: autocorr {ac[int(round(lag * R))] / ac[0]:.3f}')
    lo, hi = int(beats * 60 / 145 * R), int(beats * 60 / 110 * R)
    i = lo + np.argmax(ac[lo:hi])
    print(f'   strongest lag between {beats} beats at 145 and 110 BPM: {i / R:.3f} s -> {beats * 60 / (i / R):.2f} BPM')

for k in range(4):
    a, b = k * 62.0, min((k + 1) * 62.0, float(f['duration']))
    A.plot(f, x.mean(1).astype(np.float32), sr, out / f'features_zoom_{k + 1}.png', xlim=(a, b), width_in=40)
print(f'\nwrote zoom plots to {out}')
