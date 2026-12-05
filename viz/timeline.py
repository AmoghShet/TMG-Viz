"""The whole song on one timeline: the arrangement (arrangement.py, files.arrangement) says which look plays from when,
with per-stretch settings, and how one look hands over to the next. A stretch may carry layers: other looks drawn into
the same light as its base look, each times its strength, before the base look's lens runs once on the sum (a layer
takes the base look's pulse flash instead of its own).

The hand-over into stretch i, with L = its landing (its first leading pulse, the voice's while the voice leads; its start
when crossover = 0) and S = L - crossover:
  build-up  (fade_in > 0) from max(S - fade_in, the landing of stretch i-1) to S, stretch i's looks are drawn into
            stretch i-1's picture as layers, each times smoothstep(progress), and stay at full through the swap;
  swap      from S to L the two finished pictures mix (smoothstep; crossover = 0 is a hard cut at the start);
  leave     (fade_out > 0) stretch i-1's looks are drawn into stretch i's picture, at full through the swap, then each
            times 1 - smoothstep(progress) from L to min(L + fade_out, the next hand-over's S).
A look drawn twice into one picture takes the larger strength; a picture's base is never added to itself. The song's fade
to black applies to whatever is showing. Frames stay computable from their time alone: every stretch's settings, pulse
list and hand-over windows are fixed when the arrangement is set.

Pictures are made on the GPU: each look's engine renders its finished picture, and the mix pass fades, weights and sums
them (bit-identical to the float16 CPU mix it replaced). render.py reads the result; the section editor shows it."""
import copy
import json
import numpy as np
import moderngl
import params as P
from engine import Engine, SHADERS


def section_settings(settings, entry):
    s = copy.deepcopy(settings)
    s['look']['active'] = entry['look']
    look = s['looks'][entry['look']]
    for key, val in entry.get('set', {}).items():
        *path, last = key.split('.')
        node = look
        for k in path:
            node = node[k]
        if last not in node:
            raise KeyError(f'stretch at {entry["start"]} s: {key} is not a setting of look {entry["look"]}')
        node[last] = val
    return s


def settings_key(entry):
    return entry['look'], json.dumps(entry.get('set', {}), sort_keys=True)


def smoothstep(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def fade_windows(entries, land, from_t):
    """Per stretch i: build[i] = (from, to) of its looks' build-up inside picture i-1, leave[i] = (from, length) of the
    looks of stretch i-1 leaving picture i; None where that setting is 0 or absent."""
    n = len(entries)
    build, leave = [None] * n, [None] * n
    for i in range(1, n):
        e = entries[i]
        if e.get('fade_in', 0) > 0:
            b0 = max(from_t[i] - e['fade_in'], land[i - 1])
            if from_t[i] <= b0:
                raise ValueError(f'stretch at {e["start"]} s: no room for fade_in (its hand-over starts at {from_t[i]:.3f} s, '
                                 f'before the stretch before it lands at {land[i - 1]:.3f} s)')
            build[i] = (b0, from_t[i])
        if e.get('fade_out', 0) > 0:
            d = e['fade_out'] if i + 1 == n else min(e['fade_out'], from_t[i + 1] - land[i])
            if d <= 0:
                raise ValueError(f'stretch at {e["start"]} s: no room for fade_out (it lands at {land[i]:.3f} s, the next '
                                 f'hand-over starts at {from_t[i + 1]:.3f} s)')
            leave[i] = (land[i], d)
    return build, leave


class Timeline:
    """`pool` engines are kept and reconfigured for whichever look needs one (2 suffice for a mix of plain stretches);
    more are made while every engine is in use (layered stretches) and released again afterwards."""

    def __init__(self, settings, arrangement, ctx, width, height, points_per_pixel, pool=2):
        self.base = settings
        self.ctx, self.W, self.H, self.ppp, self.pool = ctx, width, height, points_per_pixel, pool
        self.params_cache = {}
        self.engines = {}          # settings key -> Engine, least recently used first
        self.quad = ctx.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], 'f4'))
        src = lambda f: '#version 410\n' + (SHADERS / f).read_text()
        self.mix_prog = ctx.program(vertex_shader=src('quad.vert'), fragment_shader=src('mix.frag'))
        self.mix_vao = ctx.vertex_array(self.mix_prog, [(self.quad, '2f', 'in_pos')])
        self.out = ctx.texture((width, height), 4, dtype='f2')
        self.out_fb = ctx.framebuffer(color_attachments=[self.out])
        self.set_arrangement(arrangement)

    def set_arrangement(self, arrangement):
        """Raises ValueError (leaving the arrangement set before in place) if a build-up or leave has no room."""
        entries = arrangement['stretch']
        params = [self.params_for(e) for e in entries]
        for e in entries:
            for look in e.get('layers', {}):
                self.params_for({'start': e['start'], 'look': look, 'crossover': 0.0})
        land = []
        for e, p in zip(entries, params):
            later = p.pulses.lead_t[p.pulses.lead_t >= e['start']]
            land.append(float(later[0]) if e['crossover'] > 0 and len(later) else float(e['start']))
        from_t = [l - e['crossover'] for l, e in zip(land, entries)]
        self.build, self.leave = fade_windows(entries, land, from_t)
        self.arrangement, self.entries, self.fade = arrangement, entries, arrangement['fade']
        self.keys = [settings_key(e) for e in entries]
        self.params, self.land, self.from_t = params, land, from_t
        self.duration = params[0].duration
        self.showing = []

    def params_for(self, entry):
        k = settings_key(entry)
        if k not in self.params_cache:
            self.params_cache[k] = P.Params(section_settings(self.base, entry))
        return self.params_cache[k]

    def looks_of(self, i):
        """[(settings key, settings entry, strength)] of stretch i: its base look (strength None), then its layers."""
        e = self.entries[i]
        out = [(self.keys[i], e, None)]
        for look, strength in e.get('layers', {}).items():
            le = {'start': e['start'], 'look': look, 'crossover': 0.0}
            out.append((settings_key(le), le, strength))
        return out

    def engine_for(self, key, entry, busy=()):
        """The engine for a look's settings; the least recently used free one is reconfigured, or a new one made."""
        if key in self.engines:
            self.engines[key] = self.engines.pop(key)
            return self.engines[key]
        free = [k for k in self.engines if k not in busy]
        if len(self.engines) < self.pool or not free:
            e = Engine(self.ctx, section_settings(self.base, entry), self.W, self.H)
        else:
            e = self.engines.pop(free[0])
            e.configure(section_settings(self.base, entry))
        self.engines[key] = e
        return e

    def looks_at(self, i, t):
        """[(settings key, settings entry, strength)] drawn into stretch i's picture at time t: looks_of(i), then the
        looks of the stretch after it building up, then those of the stretch before it leaving."""
        own = self.looks_of(i)
        extra = {}

        def put(k, le, s):
            if k != own[0][0] and s > 0:
                extra[k] = (extra[k][0], max(extra[k][1], s)) if k in extra else (le, s)
        for k, le, s in own[1:]:
            put(k, le, s)
        nxt = self.build[i + 1] if i + 1 < len(self.entries) else None
        if nxt and t > nxt[0]:
            a = smoothstep((t - nxt[0]) / (nxt[1] - nxt[0]))
            for k, le, s in self.looks_of(i + 1):
                put(k, le, a * (1.0 if s is None else s))
        if self.leave[i] and t < self.leave[i][0] + self.leave[i][1]:
            b = 1 - smoothstep((t - self.leave[i][0]) / self.leave[i][1])
            for k, le, s in self.looks_of(i - 1):
                put(k, le, b * (1.0 if s is None else s))
        return [own[0]] + [(k, le, s) for k, (le, s) in extra.items()]

    def _trim(self, busy):
        for k in [k for k in self.engines if k not in busy][:max(len(self.engines) - self.pool, 0)]:
            self.engines.pop(k).release()

    def keys_at(self, t):
        return {k for i, _ in self.sections_at(t) for k, _, _ in self.looks_at(i, t)}

    def warm(self, g, fps, looks):
        """Fill the pool and draw each look once on every engine, so later hand-overs never wait on a first draw."""
        entries = [{'start': 0.0, 'look': k, 'crossover': 0.0} for k in looks]
        engines = list(self.engines.values())
        while len(engines) < self.pool:
            engines.append(Engine(self.ctx, section_settings(self.base, entries[0]), self.W, self.H))
        for j, e in enumerate(engines):
            for k in range(len(entries)):
                ent = entries[(j + k) % len(entries)]
                e.configure(section_settings(self.base, ent))
                e.render(self.params_for(ent).frame_for_index(g, fps), 1000)
        self.engines = {settings_key(entries[(j + len(entries) - 1) % len(entries)]): e for j, e in enumerate(engines)}

    def prepare(self, t):
        """Have an engine configured for what shows at time t (ahead of the playhead), without touching those in use."""
        busy = self.keys_at(t - 2.0) | self.keys_at(t)
        if len(busy) <= self.pool:
            for i, _ in self.sections_at(t):
                for k, le, _ in self.looks_at(i, t):
                    if k not in self.engines:
                        self.engine_for(k, le, busy)

    def sections_at(self, t):
        """[(stretch index, weight)] showing at time t."""
        k = max(i for i, f in enumerate(self.from_t) if t >= f or i == 0)
        if k > 0 and t < self.land[k]:
            x = (t - self.from_t[k]) / self.entries[k]['crossover']
            w = x * x * (3 - 2 * x)
            return [(k - 1, 1 - w), (k, w)]
        return [(k, 1.0)]

    def fade_at(self, t):
        f0, f1 = self.fade
        return min(max((f1 - t) / (f1 - f0), 0.0), 1.0)

    def render(self, g, fps, n=None):
        """Frame g's picture as a texture; n points per look (default: points_per_pixel)."""
        t = (g + 0.5) / fps
        self.showing = []
        busy = self.keys_at(t)
        count = lambda e: e.points_for(self.ppp) if n is None else n
        for i, w in self.sections_at(t):
            (key, entry, _), *layers = self.looks_at(i, t)
            base = self.engine_for(key, entry, busy)
            frame = self.params[i].frame_for_index(g, fps)
            if not layers:
                base.render(frame, count(base))
            else:
                base.begin(frame)
                base.add_points(count(base))
                base.resolve()
                for k, le, strength in layers:
                    e = self.engine_for(k, le, busy)
                    lf = dict(self.params_for(le).frame_for_index(g, fps))
                    lf['exposure'] = lf['exposure_steady'] * frame['flash_gain'] * lf['bass_gain']
                    e.begin(lf)
                    e.add_points(count(e))
                    e.resolve()
                    base.add_light(e, strength)
                base.lens()
            self.showing.append((base, w))
        self._trim(busy)
        return self.mix(t)

    def mix(self, t):
        fade = self.fade_at(t)
        (a, wa), *rest = self.showing
        if not rest and wa == 1.0 and fade == 1.0:
            return a.final
        half = lambda x: float(np.float16(x))
        p = self.mix_prog
        a.final.use(0)
        p['uA'].value = 0
        p['uWA'].value = half(wa)
        p['uFade'].value = half(fade)
        p['uCount'].value = 1 + len(rest)
        if rest:
            b, wb = rest[0]
            b.final.use(1)
            p['uB'].value = 1
            p['uWB'].value = half(wb)
        self.out_fb.use()
        self.ctx.disable(moderngl.BLEND)
        self.mix_vao.render(moderngl.TRIANGLE_STRIP)
        return self.out

    def frame(self, g, fps):
        tex = self.render(g, fps)
        return np.frombuffer(tex.read(), np.float16).reshape(self.H, self.W, 4)[::-1, :, :3]

    @property
    def gpu_bytes(self):
        return sum(e.gpu_bytes for e in self.engines.values()) + self.W * self.H * 8
