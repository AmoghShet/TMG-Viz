"""Hand-overs with fade_in / fade_out: the editor's picture equals render.py's at the given times (pick them inside a
build-up, a swap, a leave, and where three stretches' looks share one picture); prints what each picture holds there.
The arrangement file is only read.  usage: dev/editor_vs_render_fades.py ARRANGEMENT T [T ...]"""
import math
import sys
import tempfile
from pathlib import Path
import numpy as np

VIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(VIZ))
import arrangement as A
import params as P
from editor import Editor
from render import Renderer

src = Path(sys.argv[1]).resolve()
A.load(src, P.load_settings(VIZ / 'timeline.toml')['looks'])
st = Path(tempfile.mkdtemp()) / 'settings.toml'
text = (VIZ / 'timeline.toml').read_text()
for a, b in (('active = "v1"', 'active = "timeline"'), ('arrangement = "viz/song.toml"', f'arrangement = "{src}"')):
    if text.count(a) != 1:
        raise ValueError(f'timeline.toml: expected one {a!r}')
    text = text.replace(a, b)
st.write_text(text)
ed = Editor(0.0, visible=False, save=False, arrangement_path=src)
tl = ed.timeline
times = [float(x) for x in sys.argv[2:]]
if not times:
    raise SystemExit(__doc__)
pics = {}
for t in times:
    for tt in (t - 1.0, t - 0.5, t):
        ed.draw(tt, paused=False)
    ed.ctx.finish()
    a = np.frombuffer(ed.tex.read(), np.float16).reshape(tl.H, tl.W, 4)[::-1, :, :3]
    g = math.floor(t * ed.fps)
    pics[f'{t:.2f} s'] = (g, a.copy(), [f'{A.label(tl.entries[s])} {w:.2f}: ' + ' + '.join(f'{k_[0].upper()} {1.0 if v is None else v:.2f}'
                                for k_, _, v in tl.looks_at(s, (g + 0.5) / ed.fps)) for s, w in tl.sections_at((g + 0.5) / ed.fps)])
r = Renderer(st, 'final', height=tl.H)
for name, (g, a, showing) in pics.items():
    b = r.frame(g)
    same = np.array_equal(a, b)
    print(f'{name}: frame {g}, {" | ".join(showing)}, {b.shape[1]}x{b.shape[0]}: '
          f'{"identical" if same else f"DIFFERENT (max {np.abs(a.astype(np.float32) - b.astype(np.float32)).max():.4f})"}')
