"""Layered stretches: the editor's picture equals render.py's (inside a layered stretch and inside the hand-over from
it into a plain stretch), and a layer at a vanishing strength gives the base picture. Runs on a temporary arrangement:
a copy of the given arrangement file with layers added; the real file is only read.
usage: dev/editor_vs_render_layers.py ARRANGEMENT"""
import copy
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

src = Path(sys.argv[1])
settings = P.load_settings(VIZ / 'timeline.toml')
base_arr = A.load(src, settings['looks'])
tmpdir = Path(tempfile.mkdtemp())


def with_layers(arr, t, layers):
    b = copy.deepcopy(arr)
    b['stretch'][A.index_at(b, t)]['layers'] = layers
    return b


def renderer(arr, name):
    path = tmpdir / f'{name}.toml'
    path.write_text(A.dumps(arr))
    A.load(path, settings['looks'])
    st = tmpdir / f'{name}_settings.toml'
    st.write_text((VIZ / 'timeline.toml').read_text().replace('active = "v1"', 'active = "timeline"', 1)
                  .replace('arrangement = "viz/song.toml"', f'arrangement = "{path}"', 1))
    return path, st


# 1. the editor against render.py, with V3 at 35% over the chorus stretch (V1 with its own settings)
arr = with_layers(base_arr, 100.0, {'v3': 0.35})
path, st = renderer(arr, 'layered')
ed = Editor(0.0, visible=False, save=False, arrangement_path=path)
tl = ed.timeline
i = A.index_at(arr, 100.0)
times = {f'inside the layered stretch ({A.label(arr["stretch"][i])}, 100 s)': 100.0,
         f'inside the hand-over from it into the plain stretch at {arr["stretch"][i + 1]["start"]} s': (tl.from_t[i + 1] + tl.land[i + 1]) / 2}
pics = {}
for name, t in times.items():
    for tt in (t - 1.0, t - 0.5, t):
        ed.draw(tt, paused=False)
    ed.ctx.finish()
    a = np.frombuffer(ed.tex.read(), np.float16).reshape(tl.H, tl.W, 4)[::-1, :, :3]
    pics[name] = (math.floor(t * ed.fps), a.copy(), [A.label(arr['stretch'][k]) for k, _ in tl.sections_at(t)])
r = Renderer(st, 'final', height=tl.H)
for name, (g, a, showing) in pics.items():
    b = r.frame(g)
    same = np.array_equal(a, b)
    print(f'{name}: frame {g}, showing {" | ".join(showing)}, {b.shape[1]}x{b.shape[0]}: '
          f'{"identical" if same else f"DIFFERENT (max {np.abs(a.astype(np.float32) - b.astype(np.float32)).max():.4f})"}')
# 2. a vanishing layer gives the base picture
g = math.floor(100.0 * 30)
plain = Renderer(renderer(base_arr, 'plain')[1], 'final', height=tl.H).frame(g).astype(np.float32)
for strength in (1e-4, 0.05, 0.35):
    lay = Renderer(renderer(with_layers(base_arr, 100.0, {'v3': strength}), f'v3_{strength}')[1], 'final', height=tl.H).frame(g).astype(np.float32)
    d = np.abs(lay - plain)
    print(f'V1 + V3 at {strength:g} against V1 alone, frame {g}: max difference {d.max():.5f}, mean {d.mean():.6f} '
          f'(picture values 0..1; one 8-bit step = {1 / 255:.5f})')
