"""Review sheet: reference | best earlier state | new render, side by side at the same clip times.
Part 1: every STEP s from T0 (N moments). Part 2: runs of consecutive frames, ours from each F0 (across a pulse or
re-form), the reference from the matching R0. Each clip is shown at its own aspect.
usage: three_col_sheet.py REF.mp4 BEST.mp4 NEW.mp4 NEW_LABEL OUT.jpg [--names REF,BEST] [--t0 2.0 --step 0.2 --n 15]
       [--f0 71 --r0 124] [--f0 ... --r0 ...] [--run 12]"""
import argparse
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'refs' / 'motion_study'))
from study import probe, size, decode

ap = argparse.ArgumentParser()
ap.add_argument('v1'); ap.add_argument('a'); ap.add_argument('new'); ap.add_argument('label'); ap.add_argument('out')
ap.add_argument('--t0', type=float, default=2.0); ap.add_argument('--step', type=float, default=0.2)
ap.add_argument('--n', type=int, default=15); ap.add_argument('--f0', type=int, action='append')
ap.add_argument('--r0', type=int, action='append'); ap.add_argument('--run', type=int, default=12)
ap.add_argument('--names', default='V1 reference,A baseline'); ap.add_argument('--cols', type=int, default=5)
a = ap.parse_args()
H = 320
clips = []
for p in (a.v1, a.a, a.new):
    w0, h0, fps, _ = probe(p)
    clips.append((decode(p, 2 * round(H * w0 / h0 / 2), H, 'rgb24'), fps))
names = a.names.split(',') + [a.label]
TW = sum(fr.shape[2] + 4 for fr, _ in clips) + 4


def triplet(idx, caption):
    t = Image.new('RGB', (TW, H + 16), (40, 40, 40))
    d = ImageDraw.Draw(t)
    x = 0
    for (fr, fps), i in zip(clips, idx):
        t.paste(Image.fromarray(fr[min(i, len(fr) - 1)]), (x, 16))
        x += fr.shape[2] + 4
    d.text((3, 2), caption, fill=(235, 235, 235))
    return t


cols = a.cols
parts = []
times = [a.t0 + k * a.step for k in range(a.n)]
parts.append(('every %.1f s from %.1f s (clip time)   columns in each group: %s' % (a.step, a.t0, ' | '.join(names)),
              [triplet([round(t * fps) for _, fps in clips], f'{t:.1f} s') for t in times]))
for f0, r0 in zip(a.f0 or [71], a.r0 or [124]):
    run = [triplet([r0 + j, f0 + j, f0 + j], f'ref f{r0 + j} | ours f{f0 + j} ({(f0 + j) / clips[2][1]:.2f} s)')
           for j in range(a.run)]
    parts.append((f'consecutive frames: reference from frame {r0}, ours from frame {f0}', run))
tw, th = TW, H + 16
rows = sum((len(t) + cols - 1) // cols for _, t in parts)
sheet = Image.new('RGB', (cols * (tw + 10), rows * (th + 10) + 24 * len(parts)), (20, 20, 20))
d = ImageDraw.Draw(sheet)
y = 0
for title, tiles in parts:
    d.text((4, y + 6), title, fill=(255, 220, 120))
    y += 24
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * (tw + 10), y + (i // cols) * (th + 10)))
    y += ((len(tiles) + cols - 1) // cols) * (th + 10)
sheet.save(a.out, quality=90)
print(a.out)
