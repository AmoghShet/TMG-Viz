"""Renders one moment of the active look for many seeds (or one setting swept), in the 9:16 view, as a grid.
usage: v1_survey.py OUT.jpg T KEY=V1,V2,...   e.g.  seed=0,1,2,3   or  flame.zoom=0.2,0.3
       extra fixed overrides: --set flame.blur_max=0.05 --set light.exposure=0.1"""
import argparse, copy, sys
from pathlib import Path
import numpy as np
import moderngl
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import params as P
import render as R
from engine import Engine

ap = argparse.ArgumentParser()
ap.add_argument('out'); ap.add_argument('T', type=float); ap.add_argument('sweep')
ap.add_argument('--set', action='append', default=[]); ap.add_argument('--height', type=int, default=540)
ap.add_argument('--ppp', type=float, default=2.0); ap.add_argument('--cols', type=int, default=8)
a = ap.parse_args()


def put(look, key, val):
    d = look
    parts = key.split('.')
    for k in parts[:-1]:
        d = d[k]
    old = d[parts[-1]]
    d[parts[-1]] = type(old)(val) if not isinstance(old, list) else [float(x) for x in val.split('/')]


base = P.load_settings(P.ROOT / 'viz' / 'timeline.toml')
look_name = base['look']['active']
for kv in a.set:
    k, v = kv.split('=')
    put(base['looks'][look_name], k if '.' in k else f'flame.{k}', v)
key, vals = a.sweep.split('=')
key = key if '.' in key else f'flame.{key}'
ctx = moderngl.create_standalone_context(require=410)
W, H = R.frame_size(base, a.height)
tiles = []
for v in vals.split(','):
    s = copy.deepcopy(base)
    put(s['looks'][look_name], key, v)
    prm = P.Params(s)
    e = Engine(ctx, s, W, H)
    e.render(prm.frame_for_index(round(a.T * 60), 60), e.points_for(a.ppp))
    im = Image.fromarray(R.to_u8(R.portrait(e.read(), s)))
    ImageDraw.Draw(im).text((6, 6), f'{key}={v}', fill=(255, 255, 255))
    tiles.append(im)
cols = min(a.cols, len(tiles)); rows = (len(tiles) + cols - 1) // cols
tw, th = tiles[0].size
sheet = Image.new('RGB', (cols * tw, rows * th))
for i, t in enumerate(tiles):
    sheet.paste(t, ((i % cols) * tw, (i // cols) * th))
sheet.save(a.out, quality=90)
print(a.out, sheet.size)
