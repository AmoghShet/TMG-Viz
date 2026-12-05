"""Statelessness and refine checks at the settings' fps: one still rendered in two separate processes must be
byte-identical; live-tier passes accumulated up to the final tier's point count must equal the final-tier frame.
usage: stateless_check.py T OUT_DIR [SETTINGS]   (default viz/timeline.toml)"""
import hashlib
import subprocess
import sys
from pathlib import Path
import numpy as np
import moderngl

VIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(VIZ))
import params as P
import render as R
from engine import Engine

T, out = float(sys.argv[1]), Path(sys.argv[2])
settings = Path(sys.argv[3]) if len(sys.argv) > 3 else VIZ / 'timeline.toml'
for k in (1, 2):
    subprocess.run([sys.executable, str(VIZ / 'render.py'), 'still', str(T), '--both', '--npy', '--settings', str(settings), '--out', str(out / f'run{k}')],
                   capture_output=True, check=True)
stem = f'still_{T:.3f}_1080p'
for suf in ('_16x9.png', '_9x16.png', '.npy'):
    a, b = (out / f'run{k}' / (stem + suf) for k in (1, 2))
    print(f'{stem + suf}: {hashlib.sha256(a.read_bytes()).hexdigest()[:16]} / {hashlib.sha256(b.read_bytes()).hexdigest()[:16]}'
          f'  byte-identical: {a.read_bytes() == b.read_bytes()}')

s = P.load_settings(settings)
prm = P.Params(s)
fps = s['output']['fps']
ctx = moderngl.create_standalone_context(require=410)
W, H = R.frame_size(s, s['quality']['live']['height'])
e = Engine(ctx, s, W, H)
n_live, n_final = (e.points_for(s['quality'][q]['points_per_pixel']) for q in ('live', 'final'))
frame = prm.frame_for_index(int(T * fps), fps)
e.render(frame, n_final)
final = e.read()
e.begin(frame)
passes = 0
while e.n_drawn < n_final:
    e.add_points(min(n_live, n_final - e.n_drawn))
    e.finish()
    passes += 1
print(f'refine at {W}x{H}, {fps} fps: {passes} live passes of {n_live} points -> {e.n_drawn}; '
      f'identical to the final-tier frame: {np.array_equal(e.read(), final)}')
