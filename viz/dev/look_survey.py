"""Survey / round sheet for any look: rows of our frames (9:16 or 16:9) for several candidate settings, under a row of reference frames.
Each candidate is the look of timeline.toml plus overrides (table.key=value inside looks.LOOK).
usage: v4_survey.py OUT.jpg --times 2,4.3,... --ref-times 2.2,4.4,... --cand "label|light.exposure=0.2|prism.skeleton=0" ...
       [--height 720] [--consecutive T0:N]   (N consecutive frames from T0 instead of --times)"""
import argparse
import copy
import subprocess
import sys
import tomllib
from pathlib import Path
import numpy as np
import moderngl
from PIL import Image, ImageDraw

VIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(VIZ))
import params as P
import render as R
from engine import Engine

REFS = {'v1': 'AQP8gx*.mp4', 'v2': 'AQPuWU*.mp4', 'v3': 'AQOCDv*.mp4', 'v4': 'AQOSHh*.mp4'}
TH = 320


def ref_frames(times, look):
    out = []
    for t in times:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', str(next(Path.home().glob('Downloads/' + REFS[look]))), '-frames:v', '1', '-vf', f'scale=-2:{TH}',
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
        w = len(raw) // (TH * 3)
        out.append((Image.fromarray(np.frombuffer(raw, np.uint8).reshape(TH, w, 3)), f'{look.upper()} {t:.2f}s'))
    return out


def candidate(base, spec, frames, height, fps, look, view):
    label, *ovs = spec.split('|')
    s = copy.deepcopy(base)
    s['look']['active'] = look
    for ov in ovs:
        key, val = ov.split('=', 1)
        node = s['looks'][look]
        *path, last = key.split('.')
        for k in path:
            node = node[k]
        if last not in node:
            raise KeyError(f'{key} is not a {look} setting')
        node[last] = tomllib.loads(f'x = {val}')['x']
    prm = P.Params(s)
    ctx = moderngl.create_standalone_context(require=410)
    W, H = R.frame_size(s, height)
    e = Engine(ctx, s, W, H)
    n = e.points_for(s['quality']['final']['points_per_pixel'])
    tiles = []
    for g in frames:
        e.render(prm.frame_for_index(g, fps), n)
        im = R.to_u8(R.portrait(e.read(), s) if view == 'portrait' else e.read())
        tiles.append((Image.fromarray(im).resize((round(TH * im.shape[1] / im.shape[0]), TH), Image.LANCZOS), f'{g / fps:.2f}s'))
    ctx.release()
    return label, tiles


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--times', default='2,4.3,6.1,8.7,11.2,15.5,17.9,19.4')
    ap.add_argument('--consecutive')
    ap.add_argument('--ref-times', default='2.2,4.4,4.87,6.8,9.8,10.4,10.55,22.4')
    ap.add_argument('--cand', action='append', required=True)
    ap.add_argument('--height', type=int, default=720)
    ap.add_argument('--look', default='v4')
    ap.add_argument('--view', default='portrait', choices=('portrait', 'landscape'))
    a = ap.parse_args()
    base = P.load_settings(VIZ / 'timeline.toml')
    fps = base['output']['fps']
    if a.consecutive:
        t0, n = a.consecutive.split(':')
        frames = [int(float(t0) * fps) + i for i in range(int(n))]
    else:
        frames = [int(float(t) * fps) for t in a.times.split(',')]
    rows = [(f'{a.look.upper()} reference', ref_frames([float(t) for t in a.ref_times.split(',')], a.look))]
    rows += [candidate(base, c, frames, a.height, fps, a.look, a.view) for c in a.cand]
    width = max(sum(im.width + 4 for im, _ in tiles) for _, tiles in rows) + 160
    sheet = Image.new('RGB', (width, len(rows) * (TH + 6)), (25, 25, 25))
    d = ImageDraw.Draw(sheet)
    for r, (label, tiles) in enumerate(rows):
        y = r * (TH + 6)
        d.text((6, y + 6), label.replace(' ', '\n', 3), fill=(255, 220, 120))
        x = 160
        for im, cap in tiles:
            sheet.paste(im, (x, y))
            d.text((x + 3, y + 3), cap, fill=(255, 255, 0))
            x += im.width + 4
    sheet.save(a.out, quality=90)
    print(a.out)


if __name__ == '__main__':
    main()
