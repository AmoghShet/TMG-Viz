"""Bass-layer guard rails on 9:16 clips of 0-20 s: picture brightness on bass notes / between notes, picture size (light-
weighted radius) against the sub, both against the song's sub curve at each frame time.
usage: v4_bass_check.py CLIP LABEL [CLIP LABEL ...]"""
import subprocess
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import params as P

s = P.load_settings(Path(__file__).resolve().parents[1] / 'timeline.toml')
prm = P.Params(s)
W, H, FPS = 135, 240, 30
for clip, label in zip(sys.argv[1::2], sys.argv[2::2]):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', clip, '-vf', f'scale={W}:{H}:flags=area', '-f', 'rawvideo', '-pix_fmt',
                          'gray', '-'], capture_output=True, check=True).stdout
    g = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32) / 255
    t = (np.arange(len(g)) + 0.5) / FPS
    sub = np.array([prm.normed('sub_fast', x) for x in t])
    lum = g.mean((1, 2))
    yy, xx = np.mgrid[0:H, 0:W]
    r2 = ((yy - H / 2) ** 2 + (xx - W / 2) ** 2) / W ** 2
    size = np.sqrt((g * r2).sum((1, 2)) / g.sum((1, 2)).clip(1e-9))
    live = lum > 0.01     # leaves out the 0:14 cut to black
    on, off = live & (sub >= 0.6), live & (sub <= 0.2)
    print(f'{label}: brightness on bass notes / between {lum[on].mean() / lum[off].mean():.2f} (frames {on.sum()} / {off.sum()}); '
          f'brightness vs sub r = {np.corrcoef(lum[live], sub[live])[0, 1]:+.2f}; picture size vs sub r = {np.corrcoef(size[live], sub[live])[0, 1]:+.2f}; '
          f'size on notes / between {size[on].mean() / size[off].mean():.3f}')
