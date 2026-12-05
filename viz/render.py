"""Export stills and clips with the same engine and settings as the live window.

  render.py still T [--both] [--npy]
  render.py clip A B [--both] [--dump-frame N ...]
common options: --tier final|live  --height H  --out DIR  --settings PATH
"""
import argparse
import resource
import subprocess
import sys
import time
from pathlib import Path
import numpy as np
import moderngl
from PIL import Image

import arrangement as A
import params as P
from engine import Engine
from timeline import Timeline


def frame_size(settings, height):
    width = 2 * round(height * settings['output']['aspect'] / 2)
    return width, height


def to_u8(a):
    return (np.clip(a.astype(np.float32), 0, 1) * 255 + 0.5).astype(np.uint8)


def to_u16(a):
    return (np.clip(a.astype(np.float32), 0, 1) * 65535 + 0.5).astype(np.uint16)


def portrait(a, settings):
    rot = settings['output']['portrait_rotation']
    if rot not in ('cw', 'ccw'):
        raise ValueError(f'output.portrait_rotation must be cw or ccw, not {rot!r}')
    return np.ascontiguousarray(np.rot90(a, -1 if rot == 'cw' else 1))


class Renderer:
    def __init__(self, settings_path, tier, height=None, fps=None):
        self.settings = P.load_settings(settings_path)
        q = self.settings['quality'][tier]
        self.W, self.H = frame_size(self.settings, height or q['height'])
        self.ctx = moderngl.create_standalone_context(require=410)
        self.fps = fps or self.settings['output']['fps']
        self.n_points = int(round(q['points_per_pixel'] * self.W * self.H))
        if self.settings['look']['active'] == 'timeline':
            arr = A.load(P.ROOT / self.settings['files']['arrangement'], self.settings['looks'])
            self.timeline = Timeline(self.settings, arr, self.ctx, self.W, self.H, q['points_per_pixel'])
        else:
            self.timeline = None
            self.params = P.Params(self.settings)
            self.engine = Engine(self.ctx, self.settings, self.W, self.H)

    def frame(self, g):
        if self.timeline:
            return self.timeline.frame(g, self.fps)
        self.engine.render(self.params.frame_for_index(g, self.fps), self.n_points)
        return self.engine.read()

    @property
    def gpu_bytes(self):
        return self.timeline.gpu_bytes if self.timeline else self.engine.gpu_bytes


def ffmpeg_cmd(s, out, w, h, g0, n, fps):
    e = s['export']
    return ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y',
            '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-',
            '-ss', f'{g0 / fps:.6f}', '-t', f'{n / fps:.6f}', '-i', s['files']['song'],
            '-map', '0:v', '-map', '1:a', '-map_chapters', '-1', '-map_metadata', '-1',
            '-vf', 'scale=out_color_matrix=bt709:out_range=tv',
            '-c:v', e['codec'], '-profile:v', e['profile'], '-pix_fmt', e['pix_fmt'], '-b:v', e['bitrate'],
            '-tag:v', 'hvc1', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
            '-bsf:v', 'hevc_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1',
            '-c:a', e['audio_codec'], str(out)]


def report_memory(r):
    self_mb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20
    kids_mb = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 2 ** 20
    print(f'peak RSS: this process {self_mb:.0f} MB, largest child (ffmpeg) {kids_mb:.0f} MB; '
          f'engine textures {r.gpu_bytes / 2 ** 20:.0f} MB (GPU, unified memory)')


def cmd_still(a):
    r = Renderer(a.settings, a.tier, a.height, a.fps)
    g = round(a.T * r.fps)
    t0 = time.perf_counter()
    img = r.frame(g)
    dt = time.perf_counter() - t0
    stem = a.out / f'still_{a.T:.3f}_{r.H}p'
    outs = [(f'{stem}_16x9.png', img)]
    if a.both:
        outs.append((f'{stem}_9x16.png', portrait(img, r.settings)))
    for path, im in outs:
        Image.fromarray(to_u8(im)).save(path)
        print(path)
    if a.npy:
        np.save(f'{stem}.npy', img)
        print(f'{stem}.npy')
    print(f'frame {g} (t={(g + 0.5) / r.fps:.4f} s), {r.W}x{r.H}, {r.n_points} points, {dt * 1000:.0f} ms, '
          f'mean {to_u8(img).mean() / 255:.4f}')


def cmd_clip(a):
    r = Renderer(a.settings, a.tier, a.height, a.fps)
    g0, g1 = round(a.A * r.fps), round(a.B * r.fps)
    n = g1 - g0
    if n <= 0:
        raise ValueError('clip end must be after its start')
    stem = a.out / f'clip_{a.A:.3f}_{a.B:.3f}_{r.H}p{"" if a.fps is None else f"_{a.fps:g}fps"}'
    outs = [(Path(f'{stem}_16x9.mp4'), False)] + ([(Path(f'{stem}_9x16.mp4'), True)] if a.both else [])
    procs = []
    for path, rot in outs:
        w, h = (r.H, r.W) if rot else (r.W, r.H)
        procs.append((subprocess.Popen(ffmpeg_cmd(r.settings, path, w, h, g0, n, r.fps), stdin=subprocess.PIPE), rot))
    dumps = set(a.dump_frame or [])
    t0 = time.perf_counter()
    for i in range(n):
        img = r.frame(g0 + i)
        u16 = to_u16(img)
        for proc, rot in procs:
            proc.stdin.write((portrait(u16, r.settings) if rot else u16).tobytes())
        if i in dumps:
            np.save(f'{stem}_frame{i}.npy', img)
            Image.fromarray(to_u8(img)).save(f'{stem}_frame{i}.png')
            print(f'{stem}_frame{i}.png (global frame {g0 + i})')
        if i % 60 == 59:
            el = time.perf_counter() - t0
            print(f'  {i + 1}/{n} frames, {el / (i + 1) * 1000:.0f} ms/frame', flush=True)
    for proc, _ in procs:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f'ffmpeg failed with code {proc.returncode}')
    el = time.perf_counter() - t0
    for path, _ in outs:
        print(path)
    print(f'{n} frames {r.W}x{r.H}, {r.n_points} points/frame, {el:.1f} s ({el / n * 1000:.0f} ms/frame)')
    report_memory(r)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    for name in ('still', 'clip'):
        sp = sub.add_parser(name)
        if name == 'still':
            sp.add_argument('T', type=float)
            sp.add_argument('--npy', action='store_true', help='also save the float frame')
        else:
            sp.add_argument('A', type=float)
            sp.add_argument('B', type=float)
            sp.add_argument('--dump-frame', type=int, action='append', help='save frame N of the clip as .npy and .png')
        sp.add_argument('--both', action='store_true', help='also write the 9:16 version')
        sp.add_argument('--tier', default='final')
        sp.add_argument('--height', type=int)
        sp.add_argument('--fps', type=float, help='export frame rate (default: output.fps in the settings)')
        sp.add_argument('--out', type=Path, default=P.ROOT / 'out' / 'phase1')
        sp.add_argument('--settings', type=Path, default=P.ROOT / 'viz' / 'timeline.toml')
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    {'still': cmd_still, 'clip': cmd_clip}[a.cmd](a)


if __name__ == '__main__':
    sys.exit(main())
