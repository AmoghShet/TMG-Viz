"""Readable summary of stems/features.npz: one block per stem, then stem-by-part tables.
Usage: python stems/summarise.py"""
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
F = np.load(ROOT / 'stems' / 'features.npz')
NAMES = ['drums', 'percussion', 'bass', 'synth', 'sfx', 'vocal1', 'vocal2', 'vocal3', 'vocal4', 'vocal5', 'instrumental']
BANDS = ['sub', 'bass', 'low-mid', 'high', 'air']
RATE = 20
db = lambda x: 20 * np.log10(np.maximum(x, 1e-9))
parts, starts = list(F['parts_name']), list(F['parts_start'])
ends = starts[1:] + [248.0]
mmss = lambda t: f'{int(t // 60)}:{t % 60:04.1f}'


def active(env):
    """Playing = within 40 dB of the stem's own loud level (95th percentile) and above -60 dBFS."""
    d = db(env)
    return (d > max(np.percentile(d, 95) - 40, -60))


def intervals(mask, gap=1.0, shortest=0.4):
    idx = np.flatnonzero(mask)
    if not len(idx):
        return []
    cuts = np.flatnonzero(np.diff(idx) > gap * RATE)
    a = np.concatenate(([idx[0]], idx[cuts + 1])); b = np.concatenate((idx[cuts], [idx[-1]]))
    return [(x / RATE, (y + 1) / RATE) for x, y in zip(a, b) if (y - x + 1) / RATE >= shortest]


print('=== each stem over the whole song')
for n in NAMES:
    env = F[f'{n}/env']; act = active(env)
    L, R, S = F[f'{n}/env_L'], F[f'{n}/env_R'], F[f'{n}/env_side']
    e = lambda v: float((v[act] ** 2).sum())
    bands = np.array([e(F[f'{n}/band_{b}']) for b in BANDS]); bands /= bands.sum()
    cen = F[f'{n}/centroid']; cr = float(F[f'{n}/centroid_rate'])
    ca = cen[np.interp(np.arange(len(cen)) / cr, np.arange(len(act)) / RATE, act) > 0.5]
    iv = intervals(act)
    print(f'\n{n}: peak {float(F[f"{n}/peak_db"]):.1f} dBFS, level while playing {db(np.sqrt((env[act] ** 2).mean())):.1f} dBFS, '
          f'playing {act.mean() * 100:.0f}% of the song, {len(F[f"{n}/onsets_t"])} onsets')
    print(f'  spectrum: ' + ', '.join(f'{b} {v * 100:.0f}%' for b, v in zip(BANDS, bands)) + f'; centre of brightness {np.median(ca):.0f} Hz')
    print(f'  stereo: left/right {db(np.sqrt(e(L) / e(R))):+.1f} dB, side/mid {db(np.sqrt(e(S) / e(env))):+.1f} dB')
    print('  plays: ' + '  '.join(f'{mmss(a)}-{mmss(b)}' for a, b in iv[:40]) + (f'  (+{len(iv) - 40} more)' if len(iv) > 40 else ''))

print('\n=== level per part, dB relative to that stem\'s loudest part (.. = silent)')
print(f'{"":13s}' + ''.join(f'{p[:9]:>10s}' for p in parts))
print(f'{"":13s}' + ''.join(f'{mmss(s):>10s}' for s in starts))
for n in NAMES:
    env = F[f'{n}/env']; act = active(env)
    lv = np.array([db(np.sqrt((env[int(a * RATE):int(b * RATE)] ** 2).mean())) for a, b in zip(starts, ends)])
    fr = np.array([act[int(a * RATE):int(b * RATE)].mean() for a, b in zip(starts, ends)])
    print(f'{n:13s}' + ''.join(f'{"..":>10s}' if f < 0.03 else f'{v - lv.max():>+10.0f}' for v, f in zip(lv, fr)))

print('\n=== share of each part in which the stem is playing, %')
for n in NAMES:
    act = active(F[f'{n}/env'])
    print(f'{n:13s}' + ''.join(f'{act[int(a * RATE):int(b * RATE)].mean() * 100:>10.0f}' for a, b in zip(starts, ends)))

print('\n=== onsets per second in each part')
for n in NAMES:
    o = F[f'{n}/onsets_t']
    print(f'{n:13s}' + ''.join(f'{((o >= a) & (o < b)).sum() / (b - a):>10.1f}' for a, b in zip(starts, ends)))
