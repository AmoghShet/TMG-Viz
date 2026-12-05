"""Consecutive frames at a large size: the reference's block above ours.
usage: ref_vs_ours_frames.py REF REF_T0 OURS OURS_T0 N COLS TILE_W OUT.jpg [STEP]   (STEP: every STEP-th frame)"""
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw


def frames(video, t0, n, step, tw):
    w, h = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                                    '-of', 'csv=p=0', video], capture_output=True, text=True).stdout.strip().split(','))
    th = int(round(tw * h / w / 2)) * 2
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t0:.4f}', '-i', video, '-frames:v', str(n * step), '-vf', f'scale={tw}:{th}',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, th, tw, 3)[::step][:n]


def block(fr, t0, step, cols, label):
    th, tw = fr.shape[1:3]
    rows = (len(fr) + cols - 1) // cols
    im = Image.new('RGB', (cols * tw, rows * th + 18), (20, 20, 20))
    d = ImageDraw.Draw(im)
    d.text((4, 3), label, fill=(255, 220, 120))
    for i, f in enumerate(fr):
        x, y = (i % cols) * tw, (i // cols) * th + 18
        im.paste(Image.fromarray(f), (x, y))
        d.text((x + 4, y + 3), f'{t0 + i * step / 30:.2f}', fill=(255, 255, 0))
    return im


ref, rt, ours, ot, n, cols, tw, out = sys.argv[1], float(sys.argv[2]), sys.argv[3], float(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7]), sys.argv[8]
step = int(sys.argv[9]) if len(sys.argv) > 9 else 1
a = block(frames(ref, rt, n, step, tw), rt, step, cols, f'V2 reference from {rt:.2f} s')
b = block(frames(ours, ot, n, step, tw), ot, step, cols, f'ours from {ot:.2f} s')
s = Image.new('RGB', (max(a.width, b.width), a.height + b.height + 8), (60, 60, 60))
s.paste(a, (0, 0)); s.paste(b, (0, a.height + 8))
s.save(out, quality=88)
print(out)
