"""Live-tier cost of the V4 look without touching timeline.toml's active look: renders N frames at the live tier
(same size and points as the live window) in a standalone context and reports GPU+CPU time per frame.
usage: v4_live_timing.py SETTINGS_WITH_V4_ACTIVE [START] [SECONDS]"""
import sys
import time
from pathlib import Path
import numpy as np
import moderngl
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import params as P
import render as R
from engine import Engine

s = P.load_settings(sys.argv[1])
start = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
secs = float(sys.argv[3]) if len(sys.argv) > 3 else 6.0
prm = P.Params(s)
ctx = moderngl.create_standalone_context(require=410)
W, H = R.frame_size(s, s['quality']['live']['height'])
e = Engine(ctx, s, W, H)
n = e.points_for(s['quality']['live']['points_per_pixel'])
fps = s['output']['fps']
ms = []
for i in range(int(secs * fps)):
    t0 = time.perf_counter()
    e.render(prm.frame_for_index(int(start * fps) + i, fps), n)
    ctx.finish()
    ms.append((time.perf_counter() - t0) * 1000)
ms = np.array(ms[1:])
print(f'{s["look"]["active"]} live tier {W}x{H}, {n} points: frame median {np.median(ms):.1f} ms, p95 {np.percentile(ms, 95):.1f} ms, '
      f'worst {ms.max():.1f} ms; over the {1000 / fps:.1f} ms budget {np.mean(ms > 1000 / fps) * 100:.1f}%')
