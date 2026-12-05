"""Frame time in the editor (800x450 at the final tier's density, draw + present, as playing) for one look, base + one
layer and base + two layers over the same 10 s, and for a hand-over between two layered stretches; peak memory.
Runs on temporary arrangements made from the given file (only read).  usage: dev/layer_bench.py ARRANGEMENT"""
import copy
import resource
import sys
import tempfile
import time
from pathlib import Path
import numpy as np
import glfw

VIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(VIZ))
import arrangement as A
import params as P
from editor import Editor

settings = P.load_settings(VIZ / 'timeline.toml')
src = A.load(Path(sys.argv[1]), settings['looks'])
tmp = Path(tempfile.mkdtemp())


def arrangement(name, layers):
    b = copy.deepcopy(src)
    for t, ly in layers.items():
        b['stretch'][A.index_at(b, t)]['layers'] = ly
    path = tmp / f'{name}.toml'
    path.write_text(A.dumps(b))
    return path


def run(name, path, t0, seconds):
    ed = Editor(t0, visible=False, save=False, arrangement_path=path)
    fw, fh = glfw.get_framebuffer_size(ed.window)
    sx, _ = glfw.get_window_content_scale(ed.window)
    out = ed.ctx.texture((fw, fh), 4, dtype='f1')
    fb = ed.ctx.framebuffer(color_attachments=[out])
    tl = ed.timeline
    ms, gpu, engines = [], 0, 0
    for g in range(int(t0 * 30), int((t0 + seconds) * 30)):
        t = (g + 0.5) / 30
        a = time.perf_counter()
        ed.draw(t, paused=False)
        ed.present(fb, fw, fh, sx, t)
        ed.ctx.finish()
        ms.append((time.perf_counter() - a) * 1000)
        gpu, engines = max(gpu, tl.gpu_bytes), max(engines, len(tl.engines))
    v = np.array(ms[3:])
    i = A.index_at(tl.arrangement, t0 + seconds / 2)
    print(f'{name:44s} {len(v):4d} frames: median {np.median(v):5.1f} ms, p95 {np.percentile(v, 95):5.1f}, worst {v.max():5.1f}; '
          f'over 33.3 ms: {np.mean(v > 1000 / 30) * 100:5.1f}%   (engines {engines}, GPU textures {gpu / 2 ** 20:.0f} MB)')
    glfw.terminate()


print('editor 800x450, final density (2 points per pixel), draw + present, no vsync')
run('one look: V1 (60-70 s)', arrangement('plain', {}), 60.0, 10.0)
run('base + one layer: V1 + V3 35% (60-70 s)', arrangement('one', {60.0: {'v3': 0.35}}), 60.0, 10.0)
run('base + two layers: V1 + V3 35% + V4 35% (60-70 s)', arrangement('two', {60.0: {'v3': 0.35, 'v4': 0.35}}), 60.0, 10.0)
worst = arrangement('worst', {60.0: {'v3': 0.35, 'v4': 0.35}, 100.0: {'v2': 0.35, 'v3': 0.35}})
run('hand-over V1+V3+V4 -> V1(lift)+V2+V3 (87.2-88.2 s)', worst, 87.2, 1.0)
print(f'peak RSS of this process over all runs {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20:.0f} MB')
