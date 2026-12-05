"""Section editor: the live window playing the whole song as arranged, with a strip under the picture where you say
which look plays where. What you arrange is what render.py renders: every edit is saved at once to the arrangement
file (viz/song.toml), and at launch that file is copied to out/arrangements/ with a timestamp.

  python viz/editor.py

On the strip, a hand-over shows as the arriving look's colour rising over its build-up (fade_in), a white band over
the swap (crossover) and the leaving look's colour falling over its leave (fade_out); they are set in the file.

Every edit applies to the stretch under the playhead.
  space         play / pause
  left / right  back / forward 5 s
  up / down     jump to the previous / next boundary
  click strip   move the playhead there
  1 2 3 4       the stretch under the playhead becomes V1 / V2 / V3 / V4 (its own settings and note are dropped;
                undo restores them; its layers stay, except one that is now its own look)
  shift+1 ... 4 add that look as a layer, drawn into the same light at 35%, or remove it (at most two layers)
  [ ]           the strength of the layer touched last on this stretch, down / up by 5% (5% ... 100%)
  S             split at the playhead (snaps to the song's hits and section marks; hold Option to split exactly there);
                paused, the playhead moves onto the new boundary, so the next key acts on the part from the split on
  backspace     remove the boundary at the start of this stretch (it joins the one before)
  drag          drag a boundary line in the strip to move it (snaps; hold Option to place it freely)
  X             hand-over into this stretch: hard cut <-> 0.6 s mix (its fade_in and fade_out stay as they are)
  cmd+Z         undo          shift+cmd+Z   redo
  V             16:9 / 9:16 view
  Esc           quit

  editor.py --screenshot PATH [--start T] [--script "split; assign 2; layer 3; stronger"]   save the window's picture
                                                                         (edits are not saved)
  editor.py --benchmark [--height H]                                     play the whole song without sound, timed
"""
import argparse
import math
import resource
import shutil
import time
from datetime import datetime
from pathlib import Path
import numpy as np
import glfw
import moderngl
from PIL import Image, ImageDraw, ImageFont

import arrangement as A
import params as P
from engine import SHADERS
from audio import Audio
from timeline import Timeline, smoothstep

SETTINGS = P.ROOT / 'viz' / 'timeline.toml'
LOOKS = ('v1', 'v2', 'v3', 'v4')
COLORS = {'v1': (196, 124, 60), 'v2': (128, 88, 200), 'v3': (56, 136, 206), 'v4': (186, 66, 128)}
STRIP = 90                   # strip height, points
ROWS = (16, 70)              # the blocks row inside the strip, points from its top
MARGIN = 10                  # strip side margins, points
GRAB = 5                     # how near a boundary a click grabs it, points
DRAG = 3                     # how far the cursor must travel (points) before a press on a boundary becomes a drag
FONT = '/System/Library/Fonts/Helvetica.ttc'
HELP = ('space play/pause  ·  left/right 5 s  ·  up/down boundary  ·  click: playhead  ·  1-4 look  ·  shift+1-4 layer  ·  '
        '[ ] layer strength  ·  S split  ·  backspace join  ·  drag a boundary (option: free)  ·  X cut/mix  ·  cmd+Z undo  ·  '
        'shift+cmd+Z redo  ·  V view  ·  esc quit')
PRESENT = '''
in vec2 vUv;
out vec4 o;
uniform sampler2D uImg;
uniform sampler2D uStrip;
uniform vec4 uRect;
uniform int uRotate;
uniform float uStripH;
uniform float uWidth;
uniform float uPlayX;
uniform float uPlayW;
uniform float uPlayY0;
void main(){
  vec2 fc = gl_FragCoord.xy;
  if(fc.y < uStripH){
    vec3 c = texture(uStrip, vec2(fc.x/uWidth, fc.y/uStripH)).rgb;
    if(abs(fc.x - uPlayX) < uPlayW && fc.y > uPlayY0) c = vec3(1.0, 0.86, 0.25);
    o = vec4(c, 1.0);
    return;
  }
  vec2 uv = (fc - uRect.xy)/uRect.zw;
  if(any(lessThan(uv, vec2(0.0))) || any(greaterThan(uv, vec2(1.0)))){ o = vec4(0.0, 0.0, 0.0, 1.0); return; }
  if(uRotate == 1) uv = vec2(1.0 - uv.y, uv.x);
  o = vec4(texture(uImg, uv).rgb, 1.0);
}
'''


def mmss(t):
    return f'{int(t // 60)}:{int(t % 60):02d}'


class Editor:
    def __init__(self, start, visible=True, save=True, arrangement_path=None, height=None, backup=True):
        self.settings = P.load_settings(SETTINGS)
        for k in LOOKS:
            if k not in self.settings['looks']:
                raise ValueError(f'the editor assigns {LOOKS}; look {k} is missing from {SETTINGS.name}')
        self.path = arrangement_path or P.ROOT / self.settings['files']['arrangement']
        looks = self.settings['looks']
        arr = A.load(self.path, looks)
        if save and backup:
            backup = P.ROOT / 'out' / 'arrangements' / f'{self.path.stem}_{datetime.now():%Y%m%d_%H%M%S}.toml'
            backup.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(self.path, backup)
            print(f'arrangement {self.path} (copy kept: {backup})', flush=True)
        self.history = A.History(arr, self.path if save else None, looks)
        if not glfw.init():
            raise RuntimeError('glfw.init failed')
        glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 4)
        glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 1)
        glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
        glfw.window_hint(glfw.OPENGL_FORWARD_COMPAT, True)
        glfw.window_hint(glfw.VISIBLE, visible)
        self.portrait = False
        self.window = glfw.create_window(*self.window_size(), 'TMG section editor', None, None)
        if not self.window:
            raise RuntimeError('could not open a window')
        glfw.make_context_current(self.window)
        glfw.swap_interval(1 if visible else 0)
        self.ctx = moderngl.create_context(require=410)
        q = self.settings['quality']
        h = height or self.settings['live']['editor_height']
        w = 2 * round(h * self.settings['output']['aspect'] / 2)
        self.fps = self.settings['output']['fps']
        # the final tier's density at a smaller size: the looks keep their density, so the preview shows the real look
        self.timeline = Timeline(self.settings, arr, self.ctx, w, h, q['final']['points_per_pixel'], pool=3)
        self.n = int(round(q['final']['points_per_pixel'] * w * h))
        for k in LOOKS:
            self.timeline.params_for({'start': 0.0, 'look': k, 'crossover': 0.0})
        self.duration = self.timeline.duration
        p0 = self.timeline.params[0]
        lists = [np.load(P.ROOT / self.settings['files']['features'])['hits_t']] + [p.pulses.beat_t for p in self.timeline.params_cache.values()]
        self.hits = max(lists, key=len)
        self.sections = [(s['name'], float(s['start'])) for s in self.settings['sections']]
        self.snaps = np.unique(np.concatenate([self.hits, [s for _, s in self.sections]]))
        level = p0.curves['level']
        self.level = (p0.t, level / np.percentile(level, 99))
        src = lambda body: '#version 410\n' + body
        self.prog = self.ctx.program(vertex_shader=src((SHADERS / 'quad.vert').read_text()), fragment_shader=src(PRESENT))
        self.quad = self.ctx.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], 'f4'))
        self.vao = self.ctx.vertex_array(self.prog, [(self.quad, '2f', 'in_pos')])
        self.strip_tex, self.strip_size = None, None
        self.font = ImageFont.truetype(FONT, 11 * 2)
        self.version = 0
        self.shown, self.tex = None, None
        self.message, self.message_until = '', 0.0
        self.drag = None
        self.last_layer = None       # the layer [ and ] change
        self.dirty = True            # something on screen changed that the next present must show
        self.t = start
        self.audio = None
        if visible:
            self.audio = Audio(self.settings['files']['song'])
            self.audio.seek(start)
            glfw.set_key_callback(self.window, self.on_key)
            glfw.set_mouse_button_callback(self.window, self.on_mouse)
            glfw.set_cursor_pos_callback(self.window, self.on_move)
            glfw.set_framebuffer_size_callback(self.window, lambda *_: self.mark())
            glfw.set_window_refresh_callback(self.window, lambda *_: self.mark())
        self.timeline.warm(math.floor(start * self.fps), self.fps, LOOKS)

    # --- layout -------------------------------------------------------------------------------------------------------
    def window_size(self):
        wh = self.settings['live']['window_height']
        a = self.settings['output']['aspect']
        return round(wh * a), round(wh * 4 / 3 if self.portrait else wh) + STRIP

    def x_of(self, t, width):
        return MARGIN + t / self.duration * (width - 2 * MARGIN)

    def t_of(self, x, width):
        return min(max((x - MARGIN) / (width - 2 * MARGIN) * self.duration, 0.0), self.duration - 0.01)

    def snap(self, t, free):
        return t if free else float(self.snaps[np.argmin(np.abs(self.snaps - t))])

    # --- the strip ----------------------------------------------------------------------------------------------------
    def draw_strip(self, fw, sx):
        """The strip as an image, fw pixels wide and STRIP points tall (sx pixels per point)."""
        H = int(round(STRIP * sx))
        im = Image.new('RGB', (fw, H), (18, 18, 20))
        d = ImageDraw.Draw(im, 'RGBA')
        font = self.font if sx >= 2 else ImageFont.truetype(FONT, int(11 * sx))
        y0, y1 = ROWS[0] * sx, ROWS[1] * sx
        X = lambda t: self.x_of(t, fw / sx) * sx
        tl = self.timeline
        for i, e in enumerate(tl.entries):
            a, b = X(e['start']), X(tl.entries[i + 1]['start'] if i + 1 < len(tl.entries) else self.duration)
            c = COLORS[e['look']]
            d.rectangle([a, y0, b, y1], fill=tuple(int(v * 0.55) for v in c))
            # a layered stretch: under the base colour, a band per layer in its colour, as tall as its strength
            yb = y1
            for k, v in e.get('layers', {}).items():
                h = v * 0.3 * (y1 - y0)
                d.rectangle([a, yb - h, b, yb], fill=tuple(int(c2 * 0.8) for c2 in COLORS[k]))
                yb -= h
            text = A.label(e)
            if font.getlength(text) > b - a - 8 * sx:
                text = e['look'].upper()
            if b - a > 22 * sx:
                d.text((a + 4 * sx, y0 + 3 * sx), text, fill=(255, 255, 255), font=font)
        # the song's loudness behind the blocks
        tt, lv = self.level
        xs = np.linspace(MARGIN, fw / sx - MARGIN, fw // 2)
        ts = (xs - MARGIN) / (fw / sx - 2 * MARGIN) * self.duration
        v = np.clip(np.interp(ts, tt, lv), 0, 1.2)
        pts = [(x * sx, y1 - min(vv, 1.0) * (y1 - y0 - 18 * sx)) for x, vv in zip(xs, v)]
        d.polygon([(pts[0][0], y1)] + pts + [(pts[-1][0], y1)], fill=(255, 255, 255, 46))
        d.line(pts, fill=(255, 255, 255, 110), width=max(1, int(sx)))
        # the song's fade to black
        f0, f1 = tl.fade
        for k in range(24):
            a, b = X(f0 + (f1 - f0) * k / 24), X(f0 + (f1 - f0) * (k + 1) / 24)
            d.rectangle([a, y0, b, y1], fill=(0, 0, 0, int(200 * (k + 0.5) / 24)))
        d.rectangle([X(f1), y0, X(self.duration), y1], fill=(0, 0, 0, 200))
        # stretches with their own settings
        for i, e in enumerate(tl.entries):
            if e.get('set'):
                b = X(tl.entries[i + 1]['start'] if i + 1 < len(tl.entries) else self.duration)
                d.ellipse([b - 9 * sx, y0 + 4 * sx, b - 4 * sx, y0 + 9 * sx], fill=(255, 220, 90))
        # build-ups and leaves: the arriving look's colour rising to the swap, the leaving look's falling after the landing
        for i in range(1, len(tl.entries)):
            for win, look, up in ((tl.build[i], tl.entries[i]['look'], True), (tl.leave[i], tl.entries[i - 1]['look'], False)):
                if win:
                    a, b = (win[0], win[1]) if up else (win[0], win[0] + win[1])
                    xs = np.linspace(0.0, 1.0, 17)
                    ys = [y1 - (y1 - y0) * (smoothstep(x) if up else 1 - smoothstep(x)) for x in xs]
                    d.polygon([(X(a), y1)] + [(X(a + (b - a) * x), y) for x, y in zip(xs, ys)] + [(X(b), y1)],
                              fill=COLORS[look] + (150,))
        # boundaries, and where a hand-over mixes
        for i in range(1, len(tl.entries)):
            if tl.entries[i]['crossover'] > 0:
                d.rectangle([X(tl.from_t[i]), y0, max(X(tl.land[i]), X(tl.from_t[i]) + sx), y1], fill=(255, 255, 255, 90))
            xb = X(tl.entries[i]['start'])
            d.line([(xb, y0), (xb, y1)], fill=(240, 240, 240), width=max(1, int(sx)))
        # structure marks and the time ruler
        marks = [X(s) for _, s in self.sections]
        for t in range(0, int(self.duration) + 1, 15):
            x = X(t)
            d.line([(x, y0 - 3 * sx), (x, y0)], fill=(120, 120, 120), width=1)
            if t % 30 == 0 and all(abs(x - m) > 60 * sx for m in marks if m <= x) and all(m - x > 30 * sx for m in marks if m > x):
                d.text((x + 2 * sx, 1 * sx), mmss(t), fill=(130, 130, 130), font=font)
        for name, s in self.sections:
            x = X(s)
            d.line([(x, 0), (x, y0)], fill=(230, 200, 120), width=max(1, int(sx)))
            d.text((x + 3 * sx, 1 * sx), name, fill=(230, 200, 120), font=font)
        size = 11
        while ImageFont.truetype(FONT, int(size * sx)).getlength(HELP) > fw - 2 * MARGIN * sx and size > 6:
            size -= 0.5
        d.text((MARGIN * sx, (ROWS[1] + 4) * sx), HELP, fill=(150, 150, 150), font=ImageFont.truetype(FONT, int(size * sx)))
        return im

    def upload_strip(self, fw, sx):
        size = (fw, int(round(STRIP * sx)))
        im = self.draw_strip(fw, sx).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        if self.strip_tex is None or self.strip_size != size:
            if self.strip_tex is not None:
                self.strip_tex.release()
            self.strip_tex = self.ctx.texture(size, 3, dtype='f1')
            self.strip_size = size
        self.strip_tex.write(im.tobytes())
        self.strip_version = (self.version, size)

    # --- editing ------------------------------------------------------------------------------------------------------
    def edit(self, op):
        """Apply an edit (a function of the arrangement) at the playhead; the picture and strip follow at once.
        Returns whether the arrangement changed."""
        try:
            new = op(self.history.a)
        except ValueError as e:
            self.say(str(e))
            return False
        dropped = {}
        if isinstance(new, tuple):
            new, dropped = new
        if new == self.history.a:
            return False
        try:
            A.validate(new, self.history.looks)
            self.timeline.set_arrangement(new)
        except ValueError as e:
            self.say(str(e))
            return False
        self.history.apply(new)
        self.refresh()
        if dropped:
            self.say(f'dropped with the old look: {"; ".join(f"{k} {v}" for k, v in dropped.items())} (cmd+Z brings it back)')
        return True

    def split_here(self, free):
        """Split at the playhead (snapped unless free). Paused, the playhead moves onto the new boundary, so the next
        key acts on the part from the split on; while playing it is left alone."""
        ts = self.snap(self.now(), free)
        if self.edit(lambda a: A.split(a, ts)) and not self.playing():
            self.seek(ts)

    def toggle_layer(self, look):
        """Add `look` as a layer of the stretch at the playhead, or remove it."""
        t = self.now()
        s = self.history.a['stretch'][A.index_at(self.history.a, t)]
        if look == s['look']:
            self.say(f'{look.upper()} is this stretch\'s own look')
            return
        was = look in s.get('layers', {})
        if self.edit(lambda a: A.toggle_layer(a, t, look)):
            self.last_layer = None if was else look
            self.say(f'{"removed" if was else "added"} {look.upper()} layer')

    def nudge_layer(self, delta):
        """Change the strength of the layer touched last on this stretch (or its last layer)."""
        t = self.now()
        layers = self.history.a['stretch'][A.index_at(self.history.a, t)].get('layers', {})
        if not layers:
            self.say('this stretch has no layers (shift+1-4 adds one)')
            return
        look = self.last_layer if self.last_layer in layers else list(layers)[-1]
        self.last_layer = look
        self.edit(lambda a: A.layer_strength(a, t, look, delta))
        v = self.history.a['stretch'][A.index_at(self.history.a, t)]['layers'][look]
        self.say(f'{look.upper()} layer {round(v * 100)}%')

    def playing(self):
        return bool(self.audio and self.audio.playing)

    def mark(self):
        self.dirty = True

    def changed(self):
        self.timeline.set_arrangement(self.history.a)
        self.refresh()

    def refresh(self):
        self.version += 1
        self.shown = None
        self.dirty = True

    def say(self, text):
        print(text, flush=True)
        self.message, self.message_until = text, time.monotonic() + 5.0

    def now(self):
        return self.audio.now() if self.audio else self.t

    def seek(self, t):
        t = min(max(t, 0.0), self.duration - 0.01)
        if self.audio:
            self.audio.seek(t)
        self.t = t
        self.shown = None
        self.dirty = True

    def boundary_near(self, x, width):
        tl = self.timeline
        best = None
        for i in range(1, len(tl.entries)):
            dx = abs(self.x_of(tl.entries[i]['start'], width) - x)
            if dx <= GRAB and (best is None or dx < best[1]):
                best = (i, dx)
        return best and best[0]

    def on_key(self, win, key, scancode, action, mods):
        if action not in (glfw.PRESS, glfw.REPEAT):
            return
        self.dirty = True
        free = bool(mods & glfw.MOD_ALT)
        t = self.now()
        if key == glfw.KEY_SPACE and action == glfw.PRESS:
            self.audio.toggle()
        elif key in (glfw.KEY_LEFT, glfw.KEY_RIGHT):
            self.seek(t + (5 if key == glfw.KEY_RIGHT else -5))
        elif key in (glfw.KEY_UP, glfw.KEY_DOWN):
            starts = [e['start'] for e in self.history.a['stretch']] + [self.duration]
            if key == glfw.KEY_UP:
                self.seek(max([s for s in starts if s < t - 0.05], default=0.0))
            else:
                self.seek(min([s for s in starts if s > t + 0.05], default=t))
        elif action != glfw.PRESS:
            return
        elif glfw.KEY_1 <= key <= glfw.KEY_4:
            look = LOOKS[key - glfw.KEY_1]
            if mods & glfw.MOD_SHIFT:
                self.toggle_layer(look)
            else:
                self.edit(lambda a: A.assign(a, t, look))
        elif key in (glfw.KEY_LEFT_BRACKET, glfw.KEY_RIGHT_BRACKET):
            self.nudge_layer(A.STEP if key == glfw.KEY_RIGHT_BRACKET else -A.STEP)
        elif key == glfw.KEY_S:
            self.split_here(free)
        elif key == glfw.KEY_BACKSPACE:
            self.edit(lambda a: A.merge(a, t))
        elif key == glfw.KEY_X:
            self.edit(lambda a: A.toggle_handover(a, t))
        elif key == glfw.KEY_Z and mods & glfw.MOD_SUPER:
            if (self.history.redo() if mods & glfw.MOD_SHIFT else self.history.undo()):
                self.changed()
        elif key == glfw.KEY_V:
            self.portrait = not self.portrait
            glfw.set_window_size(self.window, *self.window_size())
        elif key == glfw.KEY_ESCAPE:
            glfw.set_window_should_close(self.window, True)

    def on_mouse(self, win, button, action, mods):
        if button != glfw.MOUSE_BUTTON_LEFT:
            return
        x, y = glfw.get_cursor_pos(win)
        w, h = glfw.get_window_size(win)
        if action == glfw.PRESS and y >= h - STRIP:
            i = self.boundary_near(x, w)
            if i:
                self.drag = {'i': i, 'base': self.history.a, 'x0': x, 'moved': False}
            else:
                self.seek(self.t_of(x, w))
        elif action == glfw.RELEASE and self.drag:
            # a press and release in place changes nothing; a real drag ends where the button came up
            d, self.drag = self.drag, None
            if d['moved'] or abs(x - d['x0']) >= DRAG:
                if not self.edit(lambda a: A.move_boundary(d['base'], d['i'], self.snap(self.t_of(x, w), bool(mods & glfw.MOD_ALT)))):
                    self.changed()
            else:
                self.changed()

    def on_move(self, win, x, y):
        d = self.drag
        if not d or (not d['moved'] and abs(x - d['x0']) < DRAG):
            return
        d['moved'] = True
        w, _ = glfw.get_window_size(win)
        free = glfw.get_key(win, glfw.KEY_LEFT_ALT) == glfw.PRESS or glfw.get_key(win, glfw.KEY_RIGHT_ALT) == glfw.PRESS
        try:
            self.timeline.set_arrangement(A.move_boundary(d['base'], d['i'], self.snap(self.t_of(x, w), free)))
        except ValueError:
            return
        self.version += 1
        self.shown = None
        self.dirty = True

    # --- picture ------------------------------------------------------------------------------------------------------
    def draw(self, t, paused):
        """Frame g's picture at the final tier's density, the same one render.py makes for this arrangement at this size.
        Returns whether the picture changed."""
        g = math.floor(t * self.fps)
        key = (g, self.version)
        tl = self.timeline
        if not paused:
            tl.prepare(t + 2.0)
        if self.shown == key:
            return False
        self.shown = key
        self.tex = tl.render(g, self.fps, self.n)
        return True

    def present(self, fb, fw, fh, sx, t):
        if self.strip_tex is None or self.strip_version != (self.version, (fw, int(round(STRIP * sx)))):
            self.upload_strip(fw, sx)
        bar = STRIP * sx
        a = self.timeline.W / self.timeline.H
        ia = 1 / a if self.portrait else a
        aw, ah = fw, fh - bar
        w, h = (aw, aw / ia) if aw / ah < ia else (ah * ia, ah)
        fb.use()
        self.ctx.viewport = (0, 0, fw, fh)
        self.tex.use(0)
        self.strip_tex.use(1)
        p = self.prog
        p['uImg'].value, p['uStrip'].value = 0, 1
        p['uRect'].value = ((fw - w) / 2, bar + (ah - h) / 2, w, h)
        p['uRotate'].value = int(self.portrait)
        p['uStripH'].value = bar
        p['uWidth'].value = fw
        p['uPlayX'].value = self.x_of(t, fw / sx) * sx
        p['uPlayW'].value = max(1.0, sx)
        p['uPlayY0'].value = (STRIP - ROWS[1]) * sx
        self.ctx.disable(moderngl.BLEND)
        self.vao.render(moderngl.TRIANGLE_STRIP)

    def title(self, t, playing, fps):
        tl = self.timeline
        i = A.index_at(tl.arrangement, t)
        e = tl.entries[i]
        st = 'playing' if playing else 'paused'
        msg = f'   {self.message}' if time.monotonic() < self.message_until else ''
        return (f'TMG editor  {int(t // 60)}:{t % 60:05.2f}  {A.label(e)} (stretch {i + 1}/{len(tl.entries)}'
                f'{", own settings" if e.get("set") else ""})  {st}  {fps:.0f} fps  [{"9:16" if self.portrait else "16:9"}]{msg}')

    def run(self):
        # The window presents only when something changed: a new video frame, an edit, a key, a click or a
        # resize. Otherwise it sleeps in wait_events until the next thing is due (the next video frame while playing,
        # the title's refresh while paused). swap_interval(1) alone does not pace this loop on macOS.
        latency = self.settings['live']['display_latency']
        frames, t_last, fps = 0, time.monotonic(), 0.0
        while not glfw.window_should_close(self.window):
            playing = self.audio.playing
            t = self.audio.now() + (latency if playing else 0.0)
            if playing:
                glfw.wait_events_timeout(max((math.floor(t * self.fps) + 1) / self.fps - t, 0.0) if not self.dirty else 0.0)
            elif not self.dirty and self.shown is not None:
                glfw.wait_events_timeout(0.5)
            else:
                glfw.poll_events()
            playing = self.audio.playing
            t = self.audio.now() + (latency if playing else 0.0)
            if self.draw(t, not playing) or self.dirty:
                self.dirty = False
                fw, fh = glfw.get_framebuffer_size(self.window)
                sx, _ = glfw.get_window_content_scale(self.window)
                self.present(self.ctx.screen, fw, fh, sx, t)
                glfw.swap_buffers(self.window)
                frames += 1
            if time.monotonic() - t_last >= 0.5:
                fps = frames / (time.monotonic() - t_last)
                frames, t_last = 0, time.monotonic()
                glfw.set_window_title(self.window, self.title(t, playing, fps))
        self.audio.close()
        glfw.terminate()

    # --- without a person ---------------------------------------------------------------------------------------------
    def screenshot(self, path, script):
        for cmd in filter(None, (c.strip() for c in script.split(';'))):
            name, *arg = cmd.split()
            t = self.t
            if name == 'split':
                self.split_here(False)
                continue
            if name in ('layer', 'stronger', 'weaker'):
                self.toggle_layer(LOOKS[int(arg[0]) - 1]) if name == 'layer' else self.nudge_layer(A.STEP if name == 'stronger' else -A.STEP)
                continue
            ops = {'join': lambda a: A.merge(a, t), 'cut': lambda a: A.toggle_handover(a, t),
                   'assign': lambda a: A.assign(a, t, LOOKS[int(arg[0]) - 1])}
            self.edit(ops[name])
        fw, fh = glfw.get_framebuffer_size(self.window)
        sx, _ = glfw.get_window_content_scale(self.window)
        out = self.ctx.texture((fw, fh), 4, dtype='f1')
        fb = self.ctx.framebuffer(color_attachments=[out])
        self.draw(self.t, paused=True)
        self.present(fb, fw, fh, sx, self.t)
        im = Image.frombytes('RGBA', (fw, fh), fb.read(components=4)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        # the window's title bar is not in the framebuffer: draw its text above the picture
        bar = int(28 * sx)
        out_im = Image.new('RGB', (fw, fh + bar), (46, 46, 48))
        out_im.paste(im.convert('RGB'), (0, bar))
        ImageDraw.Draw(out_im).text((10 * sx, 6 * sx), self.title(self.t, False, 0), fill=(225, 225, 225),
                                    font=ImageFont.truetype(FONT, int(12 * sx)))
        out_im.save(path)
        print(f'{path}  ({fw}x{fh}, t={self.t:.2f} s, {self.title(self.t, False, 0)})')
        glfw.terminate()

    def benchmark(self):
        """The whole song frame by frame at the live tier (as playing, no vsync); then key-press-to-picture times."""
        fw, fh = glfw.get_framebuffer_size(self.window)
        sx, _ = glfw.get_window_content_scale(self.window)
        out = self.ctx.texture((fw, fh), 4, dtype='f1')
        fb = self.ctx.framebuffer(color_attachments=[out])
        tl = self.timeline
        n = int(self.duration * self.fps)
        ms, mix, edge = np.zeros(n), np.zeros(n, bool), np.zeros(n, bool)
        starts = [s for i in range(1, len(tl.entries)) for s in (tl.from_t[i], tl.entries[i]['start'])]
        for g in range(n):
            t = (g + 0.5) / self.fps
            t0 = time.perf_counter()
            self.draw(t, paused=False)
            self.present(fb, fw, fh, sx, t)
            self.ctx.finish()
            ms[g] = (time.perf_counter() - t0) * 1000
            mix[g] = len(tl.sections_at(t)) == 2
            edge[g] = any(abs(t - s) < 1.5 / self.fps for s in starts)
        budget = 1000 / self.fps
        print(f'play-through: {n} frames, picture {tl.W}x{tl.H} at {self.n / (tl.W * tl.H):.2f} points per pixel, '
              f'window framebuffer {fw}x{fh}, no vsync')
        for name, m in (('all frames', np.ones(n, bool)), ('at boundaries', edge), ('inside mix zones', mix),
                        ('one look', ~mix)):
            v = ms[m]
            print(f'  {name:17s} {m.sum():5d} frames: median {np.median(v):5.1f} ms, p95 {np.percentile(v, 95):5.1f}, '
                  f'worst {v.max():5.1f}; over {budget:.1f} ms: {np.mean(v > budget) * 100:5.1f}%')
        look = np.array([tl.entries[A.index_at(tl.arrangement, (g + 0.5) / self.fps)]['look'] for g in range(n)])
        for k in LOOKS:
            m = (look == k) & ~mix
            if m.any():
                v = ms[m]
                print(f'  one look, {k.upper():3s} {m.sum():5d} frames: median {np.median(v):5.1f} ms, p95 {np.percentile(v, 95):5.1f}; '
                      f'over {budget:.1f} ms: {(v > budget).sum()} frames')
        for i in range(1, len(tl.entries)):
            if tl.entries[i]['crossover'] > 0:
                m = np.array([tl.from_t[i] <= (g + 0.5) / self.fps < tl.land[i] for g in range(n)])
                print(f'  hand-over into stretch {i + 1} at {tl.land[i]:.2f} s ({tl.entries[i]["crossover"]} s): '
                      f'{(ms[m] > budget).sum()} of {m.sum()} frames over {budget:.1f} ms (median {np.median(ms[m]):.1f} ms)')
        print(f'  peak RSS {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20:.0f} MB; GPU textures '
              f'{tl.gpu_bytes / 2 ** 20:.0f} MB (engines {len(tl.engines)}, mix, strip)')
        # key press to updated picture, paused at 100 s: assign, then split
        self.t = 100.0
        self.draw(self.t, paused=True)
        self.present(fb, fw, fh, sx, self.t)
        self.ctx.finish()
        for name, op in (('assign (2)', lambda a: A.assign(a, self.t, 'v2')), ('split (S)', lambda a: A.split(a, self.snap(self.t, False)))):
            t0 = time.perf_counter()
            self.edit(op)
            self.draw(self.t, paused=True)
            self.present(fb, fw, fh, sx, self.t)
            self.ctx.finish()
            print(f'  key press to updated picture, {name}: {(time.perf_counter() - t0) * 1000:.0f} ms')
        glfw.terminate()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--start', type=float, default=0.0)
    ap.add_argument('--screenshot', type=Path, metavar='PATH')
    ap.add_argument('--script', default='', help='with --screenshot: edits at the start time, e.g. "split; assign 2"')
    ap.add_argument('--benchmark', action='store_true')
    ap.add_argument('--height', type=int, help='picture height instead of [live] editor_height (to measure other sizes)')
    a = ap.parse_args()
    if a.screenshot or a.benchmark:
        ed = Editor(a.start, visible=False, save=False, height=a.height)
        ed.screenshot(a.screenshot, a.script) if a.screenshot else ed.benchmark()
    else:
        Editor(a.start, height=a.height).run()


if __name__ == '__main__':
    main()
