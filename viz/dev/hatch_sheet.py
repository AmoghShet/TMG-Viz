"""Same frame at several strengths of the cross-hatched texture (lens.hatch.amount), full-resolution crops
at 2x, in the 9:16 view. usage: hatch_sheet.py OUT.png T AMOUNTS [--set key=val ...] [--length L]"""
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
ap.add_argument('out'); ap.add_argument('T', type=float); ap.add_argument('amounts')
ap.add_argument('--set', action='append', default=[]); ap.add_argument('--crop', default='300,700,420,300')
a = ap.parse_args()
s = P.load_settings(P.ROOT / 'viz' / 'timeline.toml')
look = s['looks'][s['look']['active']]
for kv in a.set:
    k, v = kv.split('=')
    d = look
    for part in k.split('.')[:-1]:
        d = d[part]
    d[k.split('.')[-1]] = type(d[k.split('.')[-1]])(float(v))
prm = P.Params(s)
ctx = moderngl.create_standalone_context(require=410)
W, H = R.frame_size(s, s['quality']['final']['height'])
x, y, w, h = map(int, a.crop.split(','))
tiles, full = [], []
for amt in map(float, a.amounts.split(',')):
    s2 = copy.deepcopy(s)
    s2['looks'][s['look']['active']]['lens']['hatch']['amount'] = amt
    e = Engine(ctx, s2, W, H)
    e.render(prm.frame_for_index(round(a.T * 60), 60), e.points_for(s['quality']['final']['points_per_pixel']))
    img = Image.fromarray(R.to_u8(R.portrait(e.read(), s2)))
    full.append(img.resize((360, 640), Image.LANCZOS))
    t = img.crop((x, y, x + w, y + h)).resize((w * 2, h * 2), Image.NEAREST)
    ImageDraw.Draw(t).text((8, 6), f'hatch amount {amt:g} (2x crop)', fill=(255, 255, 255))
    tiles.append(t)
cw, ch = tiles[0].size
sheet = Image.new('RGB', (cw * len(tiles), ch + 640), (30, 30, 30))
for i, (t, f) in enumerate(zip(tiles, full)):
    sheet.paste(t, (i * cw, 0))
    sheet.paste(f, (i * cw + (cw - 360) // 2, ch))
sheet.save(a.out)
print(a.out, sheet.size)
