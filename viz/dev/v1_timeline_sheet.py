"""Rows = seeds (or one row), columns = moments, 9:16 view, small. usage: v1_timeline_sheet.py OUT T0 T1 STEP SEEDS [--set k=v]"""
import argparse, sys
from pathlib import Path
import numpy as np, moderngl
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import params as P, render as R
from engine import Engine
ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('t0', type=float); ap.add_argument('t1', type=float)
ap.add_argument('step', type=float); ap.add_argument('seeds'); ap.add_argument('--set', action='append', default=[])
ap.add_argument('--height', type=int, default=270)
a = ap.parse_args()
rows = []
for seed in map(int, a.seeds.split(',')):
    s = P.load_settings(P.ROOT / 'viz' / 'timeline.toml'); lk = s['looks'][s['look']['active']]
    lk['flame']['seed'] = seed
    for kv in a.set:
        k, v = kv.split('='); d = lk
        for part in k.split('.')[:-1]: d = d[part]
        d[k.split('.')[-1]] = float(v)
    prm = P.Params(s); ctx = moderngl.create_standalone_context(require=410)
    W, H = R.frame_size(s, a.height); e = Engine(ctx, s, W, H)
    row = []
    for t in np.arange(a.t0, a.t1, a.step):
        e.render(prm.frame_for_index(round(t * 60), 60), e.points_for(2.0))
        im = Image.fromarray(R.to_u8(R.portrait(e.read(), s))); ImageDraw.Draw(im).text((4, 4), f's{seed} {t:.1f}s', fill=(255, 255, 255))
        row.append(im)
    rows.append(row)
tw, th = rows[0][0].size
sheet = Image.new('RGB', (tw * len(rows[0]), th * len(rows)))
for r, row in enumerate(rows):
    for c, im in enumerate(row): sheet.paste(im, (c * tw, r * th))
sheet.save(a.out, quality=88); print(a.out, sheet.size)
