"""Live window: plays the song with the visuals in sync. The frame time comes from the audio stream.

keys: space play/pause · left/right -5/+5 s · click the bar at the bottom to jump · 1-9 jump to a section
      V switch 16:9 / 9:16 view · C centre flare on/off (V1: on = C as approved, off = A)
      B bass layer on/off (V4) · Esc quit
Saving timeline.toml or a shader reloads it. While paused, points keep being added up to the final tier's density.

  live.py [--start T]
  live.py --benchmark SECONDS [--start T] [--points-per-pixel X] [--height H]
"""
import argparse
import math
import resource
import time
from pathlib import Path
import numpy as np
import glfw
import moderngl

from audio import Audio
import params as P
from engine import Engine, shader_files

SETTINGS = P.ROOT / 'viz' / 'timeline.toml'
BAR_POINTS = 8


class Live:
    def __init__(self, start, benchmark=False, ppp=None, height=None):
        self.settings = P.load_settings(SETTINGS)
        if self.settings['look']['active'] == 'timeline':
            raise SystemExit('[look] active = "timeline" renders with render.py; the live window plays one look at a time '
                             '(set active to a look name)')
        self.ppp_override, self.height_override = ppp, height
        self.params = P.Params(self.settings)
        if not glfw.init():
            raise RuntimeError('glfw.init failed')
        glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 4)
        glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 1)
        glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
        glfw.window_hint(glfw.OPENGL_FORWARD_COMPAT, True)
        self.portrait = False
        wh = self.settings['live']['window_height']
        self.window = glfw.create_window(round(wh * self.settings['output']['aspect']), wh, 'TMG live', None, None)
        if not self.window:
            raise RuntimeError('could not open a window')
        glfw.make_context_current(self.window)
        glfw.swap_interval(0 if benchmark else 1)
        self.ctx = moderngl.create_context(require=410)
        self.build_engine()
        self.start = start
        self.shown = None
        self.mtimes = self.watch_mtimes()
        self.last_check = 0.0
        if not benchmark:
            self.audio = Audio(self.settings['files']['song'])
            self.audio.seek(start)
            glfw.set_key_callback(self.window, self.on_key)
            glfw.set_mouse_button_callback(self.window, self.on_mouse)

    def build_engine(self):
        q = self.settings['quality']
        h = self.height_override or q['live']['height']
        w = 2 * round(h * self.settings['output']['aspect'] / 2)
        self.engine = Engine(self.ctx, self.settings, w, h)
        self.n_live = self.engine.points_for(self.ppp_override or q['live']['points_per_pixel'])
        self.n_final = self.engine.points_for(q['final']['points_per_pixel'])

    def watch_mtimes(self):
        return {p: p.stat().st_mtime for p in [SETTINGS] + shader_files()}

    def check_reload(self):
        now = time.monotonic()
        if now - self.last_check < 0.25:
            return
        self.last_check = now
        m = self.watch_mtimes()
        if m == self.mtimes:
            return
        changed = {p for p in m if self.mtimes.get(p) != m[p]} | (set(self.mtimes) - set(m))
        self.mtimes = m
        # a half-saved file must not kill the session: report and keep the last good state
        try:
            if SETTINGS in changed:
                s = P.load_settings(SETTINGS)
                self.params = P.Params(s)
                old = self.settings['quality']['live']['height']
                self.settings = s
                if s['quality']['live']['height'] != old:
                    self.build_engine()
                else:
                    self.engine.configure(s)
                    q = s['quality']
                    self.n_live = self.engine.points_for(self.ppp_override or q['live']['points_per_pixel'])
                    self.n_final = self.engine.points_for(q['final']['points_per_pixel'])
            if changed - {SETTINGS}:
                self.engine.load_shaders()
            print(f'reloaded: {", ".join(sorted(p.name for p in changed))}')
        except Exception as e:
            print(f'reload failed, keeping the previous state:\n{e}')
        self.shown = None

    def on_key(self, win, key, scancode, action, mods):
        if action != glfw.PRESS:
            return
        if key == glfw.KEY_SPACE:
            self.audio.toggle()
        elif key in (glfw.KEY_LEFT, glfw.KEY_RIGHT):
            self.audio.seek(self.audio.now() + (5 if key == glfw.KEY_RIGHT else -5))
        elif glfw.KEY_1 <= key <= glfw.KEY_9:
            i = key - glfw.KEY_1
            if i < len(self.params.sections):
                self.audio.seek(self.params.sections[i][1])
        elif key == glfw.KEY_V:
            self.portrait = not self.portrait
            wh = self.settings['live']['window_height']
            a = self.settings['output']['aspect']
            size = (round(wh * 4 / 3 / a), round(wh * 4 / 3)) if self.portrait else (round(wh * a), wh)
            glfw.set_window_size(self.window, *size)
        elif key == glfw.KEY_C:
            d = self.params.look['drive']
            d['centre_flare'] = not d['centre_flare']
            print(f'centre flare {"on" if d["centre_flare"] else "off"}', flush=True)
        elif key == glfw.KEY_B:
            b = self.params.look['bass']
            b['bass_layer'] = not b['bass_layer']
            print(f'bass layer {"on" if b["bass_layer"] else "off"}', flush=True)
        elif key == glfw.KEY_ESCAPE:
            glfw.set_window_should_close(self.window, True)
        self.shown = None

    def on_mouse(self, win, button, action, mods):
        if button != glfw.MOUSE_BUTTON_LEFT or action != glfw.PRESS:
            return
        x, y = glfw.get_cursor_pos(win)
        w, h = glfw.get_window_size(win)
        if h - y <= BAR_POINTS * 2:
            self.audio.seek(x / w * self.params.duration)
            self.shown = None

    def draw(self, t, paused):
        # one picture per video frame, the same frame the export shows; the display refreshes in between re-present it
        fps = self.settings['output']['fps']
        g = math.floor(t * fps)
        key = (paused, g)
        e = self.engine
        if not paused:
            if self.shown != key:
                self.shown = key
                e.render(self.params.frame_for_index(g, fps), self.n_live)
            return
        if self.shown != key:
            self.shown = key
            self.refine_t0 = time.monotonic()
            e.begin(self.params.frame_for_index(g, fps))
            e.add_points(self.n_live)
            e.finish()
        elif e.n_drawn < min(self.n_final, e.budget):
            e.add_points(min(self.n_live, self.n_final - e.n_drawn))
            e.finish()
            if e.n_drawn >= min(self.n_final, e.budget):
                print(f'refined {int(t // 60)}:{t % 60:05.2f} to {e.n_drawn} points in '
                      f'{time.monotonic() - self.refine_t0:.2f} s', flush=True)

    def present(self, t, refining=False):
        fw, fh = glfw.get_framebuffer_size(self.window)
        sx, _ = glfw.get_window_content_scale(self.window)
        bar = BAR_POINTS * sx
        a = self.engine.W / self.engine.H
        ia = 1 / a if self.portrait else a
        aw, ah = fw, fh - bar
        w, h = (aw, aw / ia) if aw / ah < ia else (ah * ia, ah)
        self.ctx.screen.use()
        self.ctx.viewport = (0, 0, fw, fh)
        e = self.engine
        prog = e.prog['present']
        e.final.use(0)
        prog['uImg'].value = 0
        prog['uRect'].value = ((fw - w) / 2, bar + (ah - h) / 2, w, h)
        prog['uRotate'].value = int(self.portrait)
        prog['uProgress'].value = t / self.params.duration
        prog['uBarHeight'].value = bar
        prog['uRefining'].value = int(refining)
        self.ctx.disable(moderngl.BLEND)
        e.vao['present'].render(moderngl.TRIANGLE_STRIP)
        glfw.swap_buffers(self.window)

    def run(self):
        display_latency = self.settings['live']['display_latency']
        frames, t_last = 0, time.monotonic()
        while not glfw.window_should_close(self.window):
            glfw.poll_events()
            self.check_reload()
            playing = self.audio.playing
            t = self.audio.now() + (display_latency if playing else 0.0)
            self.draw(t, not playing)
            self.present(t, refining=not playing and self.engine.n_drawn < self.n_final)
            frames += 1
            if time.monotonic() - t_last >= 0.5:
                fps = frames / (time.monotonic() - t_last)
                frames, t_last = 0, time.monotonic()
                st = 'playing' if playing else ('refining' if self.engine.n_drawn < self.n_final else 'paused, final density')
                glfw.set_window_title(self.window, f'TMG live  {int(t // 60)}:{t % 60:05.2f}  {fps:.0f} fps  '
                                      f'{self.engine.n_drawn / 1e6:.2f}M points  {st}  [{"9:16" if self.portrait else "16:9"}]  '
                                      f'[centre flare {"ON" if self.params.look["drive"]["centre_flare"] else "OFF"}]  '
                                      f'[bass {"ON" if self.params.look["bass"]["bass_layer"] else "OFF"}]')
        self.audio.close()
        glfw.terminate()

    def benchmark(self, seconds):
        fps = self.settings['output']['fps']
        n = int(seconds * fps)
        e = self.engine
        q = {k: self.ctx.query(time=True) for k in ('points', 'lens', 'present')}
        # pass 1: stages timed with GPU queries, CPU and GPU serialised per frame (frame (wall));
        # pass 2: the live loop itself, CPU and GPU overlapping; interval = time between frame submissions
        rec = {k: [] for k in ('params (CPU)', 'points (GPU)', 'lens (GPU)', 'present (GPU)', 'frame (wall)')}
        for i in range(n):
            g = math.floor(self.start * fps) + i
            t = (g + 0.5) / fps
            glfw.poll_events()
            t0 = time.perf_counter()
            frame = self.params.frame_for_index(g, fps)
            t1 = time.perf_counter()
            e.begin(frame)
            with q['points']:
                e.add_points(self.n_live)
            with q['lens']:
                e.finish()
            with q['present']:
                self.present(t)
            self.ctx.finish()
            t2 = time.perf_counter()
            rec['params (CPU)'].append((t1 - t0) * 1000)
            for k in ('points', 'lens', 'present'):
                rec[f'{k} (GPU)'].append(q[k].elapsed / 1e6)
            rec['frame (wall)'].append((t2 - t0) * 1000)
        stamps = []
        for i in range(n):
            t = (math.floor(self.start * fps) + i + 0.5) / fps
            glfw.poll_events()
            self.draw(t, paused=False)
            self.present(t)
            stamps.append(time.perf_counter())
        self.ctx.finish()
        stamps.append(time.perf_counter())
        rec['interval (as live)'] = list(np.diff(stamps) * 1000)
        fw, fh = glfw.get_framebuffer_size(self.window)
        print(f'benchmark: {n} frames from t={self.start:.2f} s, render {e.W}x{e.H}, window framebuffer {fw}x{fh}, '
              f'{self.n_live} points ({self.n_live / (e.W * e.H):.2f} per pixel), vsync off')
        print(f'{"stage (ms)":18s}{"median":>8s}{"p95":>8s}{"worst":>8s}')
        for k, v in rec.items():
            v = np.array(v[1:])
            print(f'{k:18s}{np.median(v):8.2f}{np.percentile(v, 95):8.2f}{v.max():8.2f}')
        for k in ('frame (wall)', 'interval (as live)'):
            v = np.array(rec[k][1:])
            print(f'{k}: frames over the {1000 / fps:.2f} ms budget {np.mean(v > 1000 / fps) * 100:.1f}%')
        print(f'peak RSS {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20:.0f} MB, '
              f'engine textures {e.gpu_bytes / 2 ** 20:.0f} MB')
        glfw.terminate()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--start', type=float, default=0.0)
    ap.add_argument('--benchmark', type=float, metavar='SECONDS')
    ap.add_argument('--points-per-pixel', type=float, help='override the live tier (benchmark sweeps)')
    ap.add_argument('--height', type=int, help='override the live tier render height')
    a = ap.parse_args()
    live = Live(a.start, benchmark=a.benchmark is not None, ppp=a.points_per_pixel, height=a.height)
    if a.benchmark is not None:
        live.benchmark(a.benchmark)
    else:
        live.run()


if __name__ == '__main__':
    main()
