"""Frames after several cuts, one column per cut, side by side.
usage: cuts_side_by_side.py CLIP OUT.jpg N TILE_W LABEL:T0 [LABEL:T0 ...]   (T0 = first frame of the cut, clip seconds)"""
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw

clip, out, n, tw = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
cols = [a.rsplit(':', 1) for a in sys.argv[5:]]
w, h = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                                '-of', 'csv=p=0', clip], capture_output=True, text=True).stdout.strip().split(','))
th = int(round(tw * h / w / 2)) * 2
im = Image.new('RGB', (len(cols) * (tw + 6), n * th + 20), (40, 40, 40))
d = ImageDraw.Draw(im)
for c, (label, t0) in enumerate(cols):
    t0 = float(t0)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t0:.4f}', '-i', clip, '-frames:v', str(n), '-vf', f'scale={tw}:{th}',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, th, tw, 3)
    x = c * (tw + 6)
    d.text((x + 4, 4), label, fill=(255, 220, 120))
    for i, f in enumerate(fr):
        im.paste(Image.fromarray(f), (x, 20 + i * th))
        d.text((x + 4, 20 + i * th + 3), f'{t0 + i / 30:.2f}', fill=(255, 255, 0))
im.save(out, quality=88)
print(out)
