"""One look-matching round: renders 4 moments at the final tier, shows each in the 9:16 view scaled to the
reference size beside a reference frame, prints the scorecard, saves the sheet with a one-line note.
usage: v1_round.py N "note" [--set key=val ...] [--times 50,58,66,74] [--refs f0001,f0099,f0191,f0300]"""
import argparse, copy, sys
from pathlib import Path
import numpy as np
import moderngl
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import params as P
import render as R
import compare as C
from engine import Engine

OUT = P.ROOT / 'out' / 'phase2' / 'v1'
ap = argparse.ArgumentParser()
ap.add_argument('n', type=int); ap.add_argument('note')
ap.add_argument('--set', action='append', default=[])
ap.add_argument('--times', default='50,58,66,74'); ap.add_argument('--refs', default='f0001,f0099,f0191,f0300')
ap.add_argument('--tier', default='final')
a = ap.parse_args()
s = P.load_settings(P.ROOT / 'viz' / 'timeline.toml')
look = s['looks'][s['look']['active']]
for kv in a.set:
    k, v = kv.split('=')
    d = look
    for part in k.split('.')[:-1]:
        d = d[part]
    old = d[k.split('.')[-1]]
    d[k.split('.')[-1]] = [float(x) for x in v.split('/')] if isinstance(old, list) else type(old)(v)
prm = P.Params(s)
ctx = moderngl.create_standalone_context(require=410)
W, H = R.frame_size(s, s['quality'][a.tier]['height'])
e = Engine(ctx, s, W, H)
n = e.points_for(s['quality'][a.tier]['points_per_pixel'])
pairs, ours_small = [], []
for t, ref in zip(map(float, a.times.split(',')), a.refs.split(',')):
    e.render(prm.frame_for_index(round(t * 60), 60), n)
    img = R.portrait(e.read(), s)
    rim = Image.open(OUT / 'ref' / 'frames' / f'{ref}.jpg').convert('RGB')
    oim = Image.fromarray(R.to_u8(img)).resize(rim.size, Image.LANCZOS)
    for im, lab in ((oim, f'ours t={t:g}s'), (rim, f'ref {ref}')):
        C.label(im, lab)
    pairs += [oim, rim]
    ours_small.append(np.asarray(oim.resize((160, 284)), np.float32) / 255)
    print(C.fmt(f'ours t={t:5.1f}', C.metrics(np.asarray(oim.resize((160, 284)), np.float32)[None] / 255)),
          '|', C.fmt(ref, C.metrics(np.asarray(rim.resize((160, 284)), np.float32)[None] / 255)).split(': ', 1)[1])
print(C.fmt('ours, 4 stills', C.metrics(np.stack(ours_small))))
w, h = pairs[0].size
sc = 0.5
sheet = Image.new('RGB', (int(w * sc) * len(pairs) + 6 * (len(pairs) // 2), int(h * sc) + 24), (50, 50, 50))
x = 0
for i, im in enumerate(pairs):
    sheet.paste(im.resize((int(w * sc), int(h * sc)), Image.LANCZOS), (x, 0))
    x += int(w * sc) + (6 if i % 2 else 0)
ImageDraw.Draw(sheet).text((6, int(h * sc) + 6), f'round {a.n}: {a.note}  ' + ' '.join(a.set), fill=(240, 240, 240))
out = OUT / 'rounds' / f'round_{a.n:02d}.jpg'
sheet.save(out, quality=92)
print(out)
