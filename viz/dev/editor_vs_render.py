"""The editor's picture equals render.py's for the same arrangement, at the editor's size and the final tier's points per pixel:
inside a stretch, inside a mix zone and inside the fade.  usage: dev/editor_vs_render.py"""
import math
import sys
import tempfile
from pathlib import Path
import numpy as np

VIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(VIZ))
import params as P
from editor import Editor
from render import Renderer

times = {'inside a stretch (V1, 100 s)': 100.0, 'inside the V2 -> V3 mix zone': None, 'inside the fade (235 s)': 235.0}
ed = Editor(0.0, visible=False, save=False)
tl = ed.timeline
i = next(i for i, e in enumerate(tl.entries) if e['look'] == 'v3')
times['inside the V2 -> V3 mix zone'] = (tl.from_t[i] + tl.land[i]) / 2
pics = {}
for name, t in times.items():
    # the editor plays: frames step through, so its engines carry whatever came before
    for tt in (t - 1.0, t - 0.5, t):
        ed.draw(tt, paused=False)
    ed.ctx.finish()
    a = np.frombuffer(ed.tex.read(), np.float16).reshape(tl.H, tl.W, 4)[::-1, :, :3]
    pics[name] = (math.floor(t * ed.fps), a.copy(), len(tl.sections_at(t)))
settings = Path(tempfile.mkdtemp()) / 'timeline_settings.toml'
settings.write_text((VIZ / 'timeline.toml').read_text().replace('active = "v1"', 'active = "timeline"', 1))
r = Renderer(settings, 'final', height=tl.H)
for name, (g, a, n) in pics.items():
    b = r.frame(g)
    same = a.shape == b.shape and np.array_equal(a, b)
    print(f'{name}: frame {g}, {n} look(s) showing, {b.shape[1]}x{b.shape[0]}: '
          f'{"identical" if same else f"DIFFERENT (max diff {np.abs(a.astype(np.float32) - b.astype(np.float32)).max():.4f})"}')
