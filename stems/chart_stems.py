"""Chart: which stem plays in each bar of Today's Modern Graves. Reads stems/features.npz, writes stems/stems_by_bar.png.
Usage: python stems/chart_stems.py"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

ROOT = Path(__file__).resolve().parents[1]
F = np.load(ROOT / 'stems' / 'features.npz')
BAR, ORIGIN, RATE, NB = 240 / 132.0, 0.152, 20, 136
RAMP = ['#cce3fd', '#b6d5f8', '#9dc8f7', '#84b9f3', '#6aabf1', '#519ced', '#338ced', '#257de0', '#2370cd', '#1b64be', '#1757ac', '#0f4a96', '#0e3d7e']
INK, INK2, GRID = '#191919', '#666666', '#e7e7e7'
FLOOR = -30.0
ROWS = [('drums: low thumps', 'hits', 0, 'enter at bar 8; about twice as many from 2:47'),
        ('drums: mid hits', 'hits', 1, 'there from the first bar'),
        ('drums: bright ticks', 'hits', 2, '0:29 to 2:00; a few strays later'),
        ('percussion', 'percussion', ('env',), 'chorus only'),
        ('bass', 'bass', ('env',), 'short pulses; held 2-bar notes from 2:04; ends 3:27'),
        ('synth', 'synth', ('env',), 'fades in at 0:29; dark at 2:04, opens by 3:00'),
        ('SFX', 'sfx', ('env',), 'four one-off events'),
        ('vocal 1', 'vocal1', ('env',), 'lead'),
        ('vocal 2', 'vocal2', ('env',), 'bridge pair'),
        ('vocal 3', 'vocal3', ('env',), "the lead's double, chopped into eighth notes"),
        ('vocal 4', 'vocal4', ('env',), 'bridge pair (same notes as vocal 2)'),
        ('vocal 5', 'vocal5', ('env',), 'second voice beside the lead'),
        ('instrumental', 'instrumental', ('env',), 'the bounce: sounds to 4:04 (a low pulse after 3:45)')]
PARTS = [('"It\'s a build"', 1), ('"diff"', 9), ('"more"', 17), ('"Calm vocals"', 25), ('"Bridge"', 41), ('"Chorus"', 49),
         ('"Intro\nlike\nbuild"', 65), ('"vibe\nswitch"', 69), ('"Vocals come in"\n(slow build starts)', 77), ('slow build,\n2nd part', 93),
         ('slow build,\n3rd part', 101), ('"Outro fade out"', 117)]
H = np.load(ROOT / 'stems' / 'drum_hits.npz')


def hits_per_bar(k):
    kind = H['kinds_low_to_high'][k]
    sel = H['kind'] == kind
    idx = np.floor((H['t'][sel] - ORIGIN) / BAR).astype(int)
    e = np.bincount(idx[idx >= 0], weights=10 ** (H['level'][sel][idx >= 0] / 10), minlength=NB)[:NB]
    d = 10 * np.log10(np.maximum(e, 1e-12))
    d -= d.max()
    return np.where(e == 0, np.nan, np.clip(d, FLOOR, 0))


def per_bar(stem, fields):
    e = np.sqrt(sum(F[f'{stem}/{f}'].astype(np.float64) ** 2 for f in fields))
    v = np.array([np.sqrt((e[int((ORIGIN + i * BAR) * RATE):int((ORIGIN + (i + 1) * BAR) * RATE)] ** 2).mean()) for i in range(NB)])
    d = 20 * np.log10(np.maximum(v, 1e-9))
    d -= d.max()
    return np.where(d < -40, np.nan, np.clip(d, FLOOR, 0))


grid = np.array([hits_per_bar(f) if s == 'hits' else per_bar(s, f) for _, s, f, _ in ROWS])
fig, ax = plt.subplots(figsize=(17, 6.6), dpi=150)
fig.subplots_adjust(left=0.09, right=0.745, top=0.78, bottom=0.12)
cmap = LinearSegmentedColormap.from_list('blue', RAMP)
mesh = ax.pcolormesh(np.arange(NB + 1), np.arange(len(ROWS) + 1), grid, cmap=cmap, vmin=FLOOR, vmax=0, edgecolors='white', linewidth=0.5)
ax.invert_yaxis()
ax.set_yticks(np.arange(len(ROWS)) + 0.5, [r[0] for r in ROWS], fontsize=9.5, color=INK)
for i, r in enumerate(ROWS):
    ax.text(NB + 1.2, i + 0.5, r[3], va='center', ha='left', fontsize=8.5, color=INK2)
for y in (3, 7, 12):
    ax.axhline(y, color='white', linewidth=5)
starts = [b for _, b in PARTS]
for (name, b), e in zip(PARTS, starts[1:] + [NB + 1]):
    ax.axvline(b - 1, color=INK2, linewidth=0.7, ymin=0, ymax=1.035, clip_on=False)
    ax.text((b - 1 + e - 1) / 2, -0.45, name, ha='center', va='bottom', fontsize=8, color=INK, linespacing=1.05)
    t = ORIGIN + (b - 1) * BAR
    ax.text(b - 1, len(ROWS) + 0.25, f'{int(round(t) // 60)}:{int(round(t) % 60):02d}', ha='center', va='top', fontsize=8, color=INK2)
    ax.text(b - 1, len(ROWS) + 0.85, f'bar {b}', ha='center', va='top', fontsize=6, color=INK2)
ax.set_xticks([])
ax.tick_params(length=0)
for s in ax.spines.values():
    s.set_visible(False)
ax.set_xlim(0, NB)
fig.text(0.09, 0.955, 'Which stem plays in each bar', fontsize=15, color=INK, weight='bold', ha='left')
fig.text(0.09, 0.925, "Today's Modern Graves, 132 BPM. One cell = one bar (1.82 s). Darker = louder, against that row's own loudest bar; blank = silent.\n"
         'Columns are the whiteboard parts, placed on the bar lines.', fontsize=9, color=INK2, ha='left', va='top', linespacing=1.4)
cax = fig.add_axes([0.09, 0.035, 0.13, 0.018])
cb = fig.colorbar(mesh, cax=cax, orientation='horizontal', ticks=[FLOOR, -20, -10, 0])
cb.ax.set_xticklabels(['30 dB quieter', '20', '10', 'loudest bar'], fontsize=7.5, color=INK2)
cb.outline.set_visible(False)
cb.ax.tick_params(length=0)
fig.savefig(ROOT / 'stems' / 'stems_by_bar.png', facecolor='white')
