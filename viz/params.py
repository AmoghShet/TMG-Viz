"""timeline.toml + features.npz -> per-frame values.

Smoothing has memory, so it runs over the whole song when settings load. A frame only looks values up
at its own time, which keeps frames stateless.
"""
import tomllib
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def load_settings(path):
    with open(path, 'rb') as fh:
        s = tomllib.load(fh)
    if 'timeline' in s:
        raise ValueError(f'{path}: [[timeline]] is no longer read from settings; the arrangement lives in files.arrangement')
    return s


def active_look(settings):
    return settings['looks'][settings['look']['active']]


def silence_intervals(level_fast, rate, threshold_db, min_length):
    db = 20 * np.log10(level_fast + 1e-12)
    q = np.concatenate([[0], (db < threshold_db).astype(np.int8), [0]])
    d = np.diff(q)
    s, e = np.where(d == 1)[0], np.where(d == -1)[0]
    keep = (e - s) / rate >= min_length
    return np.stack([s[keep] / rate, e[keep] / rate], 1) if keep.any() else np.zeros((0, 2))


def follow(x, rate, attack, release):
    a_up = 1 - np.exp(-1 / (attack * rate))
    a_dn = 1 - np.exp(-1 / (release * rate))
    out = np.empty(len(x), np.float64)
    y = 0.0
    for i, v in enumerate(x.tolist()):
        y += (a_up if v > y else a_dn) * (v - y)
        out[i] = y
    return out


def smooth_weighted(x, w, rate, tau):
    num = follow(x * w, rate, tau, tau)
    den = follow(w, rate, tau, tau)
    # undefined where the weight is ~0 (digital silence); 0 there
    return np.where(den > 1e-12, num / np.maximum(den, 1e-12), 0.0)


VARIATIONS = ['linear', 'sinusoidal', 'spherical', 'swirl', 'horseshoe', 'bubble', 'julia', 'disc', 'blur', 'gaussian']  # shader slots: 3 x vec4, last 2 free
MAX_TRANSFORMS = 6


class Flame:
    """A seeded set of 2D transforms (affine + variation mix) that drift with time.

    Each affine is rotation x (a scale in the contraction range, and a second scale at a bounded ratio to it) x a small
    shear. The drift moves those quantities, so a transform can stretch into filaments but never collapses onto a line.
    """

    def __init__(self, cfg):
        unknown = set(cfg['variations']) - set(VARIATIONS)
        if unknown:
            raise ValueError(f'unknown variations {sorted(unknown)}; known: {VARIATIONS}')
        n = cfg['transforms']
        if not 1 <= n <= MAX_TRANSFORMS:
            raise ValueError(f'flame.transforms must be 1..{MAX_TRANSFORMS}')
        rng = np.random.default_rng(cfg['seed'])
        pool = np.array([cfg['variations'].get(v, 0.0) for v in VARIATIONS], np.float64)
        pool /= pool.sum()
        lo, hi = cfg['contraction']
        self.n = n
        rlo, rhi = cfg['anisotropy']
        # per transform: angle, log scale, log ratio of the second scale to the first, shear, offset x, offset y
        self.base = np.stack([rng.uniform(0, 2 * np.pi, n), np.log(rng.uniform(lo, hi, n)), np.log(rng.uniform(rlo, rhi, n)),
                              rng.uniform(-0.3, 0.3, n), rng.uniform(-cfg['spread'], cfg['spread'], n),
                              rng.uniform(-cfg['spread'], cfg['spread'], n)], 1)
        self.vars = np.zeros((n, 12))
        for j in range(n):
            k = int(rng.integers(1, 3))
            pick = rng.choice(len(VARIATIONS), k, replace=False, p=pool)
            self.vars[j, pick] = rng.dirichlet(np.ones(k))
        order = rng.permutation(n)
        w = rng.uniform(0.2, 1.0, n)
        w /= w.sum()
        self.cumw = np.cumsum(w)
        # each transform takes the palette position at the middle of its share of the steps, so (with colour
        # following the last transform) palette entries occur in the reference's own proportions
        edges = np.concatenate([[0.0], np.cumsum(w[order])])
        self.color = np.empty(n)
        self.color[order] = (edges[:-1] + edges[1:]) / 2
        self.freq = rng.uniform(0.5, 1.5, (n, 6, 3))
        self.phase = rng.uniform(0, 2 * np.pi, (n, 6, 3))
        self.seam_freq = rng.uniform(0.5, 1.5, (4, 3))
        self.seam_phase = rng.uniform(0, 2 * np.pi, (4, 3))
        self.log_lo, self.log_hi = np.log(lo), np.log(hi)
        self.log_rlo, self.log_rhi = np.log(rlo), np.log(rhi)

    def at(self, phase, cfg):
        sarg = 2 * np.pi * self.seam_freq * cfg['seam_speed'] * phase + self.seam_phase
        seam = 1 - cfg['seam'] * (0.5 + 0.5 * np.sin(sarg).mean(-1))
        padf = lambda a, k: [float(x) for x in np.ravel(a)] + [0.0] * (k - np.size(a))
        pad4 = lambda a: [tuple(map(float, r)) for r in a] + [(0.0,) * 4] * (MAX_TRANSFORMS - self.n)
        return {'n': self.n, 'cumw': padf(self.cumw, 6), 'C': padf(self.color, 6),
                'GB': padf(self.base, 36), 'GF': padf(self.freq * cfg['evolve_speed'], 108), 'GP': padf(self.phase + 2 * np.pi * self.freq * cfg['evolve_speed'] * cfg['evolve_offset'], 108),
                'range': (float(self.log_lo), float(self.log_hi), float(self.log_rlo), float(self.log_rhi)),
                'V1': pad4(self.vars[:, :4]), 'V2': pad4(self.vars[:, 4:8]), 'V3': pad4(self.vars[:, 8:]),
                'seam': tuple(map(float, seam))}


def envelope(dt, attack, decay):
    """Pulse shape: rises with time constant attack, falls with decay; peak normalised to 1; zero before dt = 0."""
    e = np.where(dt >= 0, (1 - np.exp(-np.maximum(dt, 0) / attack)) * np.exp(-np.maximum(dt, 0) / decay), 0.0)
    peak = (1 - attack / (attack + decay)) * (attack / (attack + decay)) ** (attack / decay) if attack > 0 else 1.0
    return e / peak


def peaks(x, rate, min_gap, prominence):
    """Pulse times and strengths: peaks of x (already in units of its 95th percentile), smoothed over 9 samples."""
    import scipy.signal as ss
    x = np.convolve(x, np.ones(9) / 9, 'same')
    pk, _ = ss.find_peaks(x, distance=max(1, int(min_gap * rate)), prominence=prominence)
    return pk / rate, np.clip(x[pk], 0, 1.5)


def fill_gaps(on, n):
    """on with every run of False shorter than n samples between two True runs set True."""
    d = np.diff(np.concatenate([[0], on.astype(np.int8), [0]]))
    s, e = np.where(d == 1)[0], np.where(d == -1)[0]
    out = on.copy()
    for a, b in zip(e[:-1], s[1:]):
        if b - a < n:
            out[a:b] = True
    return out


VOICE_STREAM = 1   # the voice pulses' draws come from their own random streams (each seed + this), never the beat's


class Voice:
    """While the voice sings it leads the looks' reactions ([voice]). lead: 0..1 on the feature grid, 1 while it sings
    (its level above threshold_db, held through gaps shorter than `hold`), eased in over `ease` before it starts and out
    over `ease` after it stops, times [voice] lead; full: where it fully leads, whatever [voice] lead is. onset: the
    voice's onset strength while it sings, in units of its 95th percentile there (each look picks its voice pulses, the
    starts of sung syllables and notes, from it as it picks its beat pulses from the pump). level: the voice's level."""

    def __init__(self, cfg, path, grid):
        from scipy.ndimage import distance_transform_edt
        if cfg['ease'] <= 0 or not 0 <= cfg['lead'] <= 1 or not 0 <= cfg['beat_share'] <= 1:
            raise ValueError('[voice] needs ease > 0, lead and beat_share within 0..1')
        v = np.load(path)
        rate = int(v['feat_rate'])
        if len(v['t']) != len(grid):
            raise ValueError(f'{path} does not match features.npz; run voice.py')
        lev = v['level'].astype(np.float64)
        db = 20 * np.log10(np.maximum(lev, 1e-12) / np.percentile(lev[lev > 1e-5], 95))
        sing = fill_gaps(db > cfg['threshold_db'], int(cfg['hold'] * rate))
        if not sing.any():
            raise ValueError('[voice]: the voice never sings above threshold_db')
        x = np.clip(1 - distance_transform_edt(~sing) / rate / cfg['ease'], 0, 1)
        self.grid, self.rate, self.beat_share = grid, rate, cfg['beat_share']
        self.ease = x * x * (3 - 2 * x)
        self.full = self.ease >= 1.0
        self.lead = cfg['lead'] * self.ease
        on = v['onset'].astype(np.float64) * sing
        self.onset = on / np.percentile(on[sing], 95)
        self.level = v['level'].astype(np.float64)

    def w(self, t):
        return np.interp(t, self.grid, self.lead)

    def full_at(self, t):
        return np.interp(t, self.grid, self.ease) >= 1.0


class Pulses:
    """The pulse list of PLAN 6.8 for the whole song, worked out when the settings load. Beat pulses: a feature's peaks
    (the song's own pulse, e.g. pump), or a seeded irregular clock (gap_min..gap_max). Voice pulses (picked from the
    voice's onset strength with the same min_gap and prominence) join them while the voice leads (w = Voice.lead): a beat
    pulse at its strength x (1 - w (1 - beat_share)), a voice pulse at its strength x w x voice_scale. voice_scale makes the
    voice pulses' summed strength, over the time the voice fully leads, (1 - beat_share) x the beat pulses' there, so the
    total reaction stays what the beat gave and the voice gives (1 - beat_share) of it.
    t, s: every pulse with a strength above 0, in time order; `draw` is its place in [beat pulses, voice pulses], each
    list in its own order, so per-pulse draws made per list never shift a beat pulse's draw when voice pulses join.
    lead_t (lead_draw): the pulses that set off what happens once per pulse, with no size (a V4 shape state, a V2 cut,
    a hand-over landing): voice pulses where w >= 0.5, beat pulses elsewhere."""

    def __init__(self, cfg, f, rate, duration, seed, voice):
        if cfg['source'] == 'clock':
            rng = np.random.default_rng(seed + 2000)
            gaps = rng.uniform(cfg['gap_min'], cfg['gap_max'], int(duration / cfg['gap_min']) + 2)
            bt = np.cumsum(gaps)
            bt = bt[bt < duration]
            bs = rng.uniform(0.5, 1.0, len(bt))
        else:
            x = f[cfg['source']].astype(np.float64)
            bt, bs = peaks(x / np.percentile(x, 95), rate, cfg['min_gap'], cfg['prominence'])
        vt, vs = peaks(voice.onset, voice.rate, cfg['min_gap'], cfg['prominence'])
        voice_sum = vs[voice.full_at(vt)].sum()
        if voice_sum <= 0:
            raise ValueError('no voice pulses where the voice fully leads')
        self.voice_scale = (1 - voice.beat_share) * bs[voice.full_at(bt)].sum() / voice_sum
        self.beat_t, self.n_beat, self.n_voice = bt, len(bt), len(vt)
        wb, wv = voice.w(bt), voice.w(vt)
        t = np.concatenate([bt, vt])
        s = np.concatenate([bs * (1 - wb * (1 - voice.beat_share)), vs * wv * self.voice_scale])
        w = np.concatenate([wb, wv])
        is_voice = np.arange(len(t)) >= self.n_beat
        keep = np.where(s > 0)[0]
        keep = keep[np.argsort(t[keep], kind='stable')]
        self.t, self.s, self.voice, self.draw = t[keep], s[keep], is_voice[keep], keep
        leads = np.where(self.voice, w[keep] >= 0.5, w[keep] < 0.5)
        self.lead_t, self.lead_draw = self.t[leads], self.draw[leads]

    def curve(self, grid, shape, pick=None):
        """Sum of strength x shape(t - pulse time) over all pulses (or those where pick is true), sampled on grid.
        shape(dt) is zero for dt < 0."""
        out = np.zeros(len(grid))
        rate = 1 / (grid[1] - grid[0])
        sel = np.ones(len(self.t), bool) if pick is None else pick
        for t, s in zip(self.t[sel], self.s[sel]):
            i0 = int(t * rate)
            seg = slice(i0, min(len(grid), i0 + int(4 * rate)))
            out[seg] += s * shape(grid[seg] - t)
        return out


class Drive:
    """Song-driven motion from the pulse list. A kick curve whose integral is the phase looks move by (a jump of
    `kick` phase units per pulse, settling over kick_decay, a slow creep of `drift` between pulses), a flash curve
    (up in about a frame, down over a few), per-pulse colour casts, and per-half-arm flares on chosen pulses.
    Everything is built for the whole song at load, so a frame only looks values up."""

    def __init__(self, cfg, pulses, grid, rate, seed, chord_t):
        self.pulses = pulses
        kd = cfg['kick_decay']
        kick = pulses.curve(grid, lambda dt: np.exp(-dt / kd) / kd)
        # chord changes jump the phase too (a new arrangement on each chord), settling over chord_decay
        cd = cfg['chord_decay']
        chord = np.zeros(len(grid))
        for t in chord_t:
            i0 = int(t * rate)
            seg = slice(i0, min(len(grid), i0 + int(4 * rate)))
            chord[seg] += np.exp(-(grid[seg] - t) / cd) / cd
        self.rate = cfg['drift'] + cfg['kick'] * kick + cfg['chord_kick'] * chord
        self.phase = np.concatenate([[0.0], np.cumsum((self.rate[1:] + self.rate[:-1]) / 2) / rate])
        self.flash = pulses.curve(grid, lambda dt: envelope(dt, cfg['flash_attack'], cfg['flash_decay']))
        beat = self._draws(pulses.n_beat, [np.random.default_rng(seed + k) for k in (1000, 3000, 2000)], cfg)
        voice = self._draws(pulses.n_voice, [np.random.default_rng([seed + k, VOICE_STREAM]) for k in (1000, 3000, 2000)], cfg)
        self.arm_freq, self.arm_phase, self.arm_freq2, self.arm_phase2 = (beat[k] for k in ('arm_freq', 'arm_phase', 'arm_freq2', 'arm_phase2'))
        each = lambda k: np.concatenate([beat[k], voice[k]], -1)[..., pulses.draw]
        self.pulse_tint, pick, width, amp, fire = (each(k) for k in ('tint', 'pick', 'width', 'amp', 'fire'))
        probe = self._arm_noise(np.linspace(0, 500, 20000), cfg)
        self.arm_lo = np.quantile(probe, cfg['arm_off'], axis=1)
        self.arm_hi = np.quantile(probe, 0.97, axis=1)
        self.arm_flare = np.zeros((4, len(grid)))
        for k in range(4):
            for i in np.where(pick[k] < cfg['arm_rate'])[0]:
                t, w = pulses.t[i], width[k, i]
                i0 = int(t * rate)
                seg = slice(i0, min(len(grid), i0 + int(w * rate) + 1))
                x = np.clip((grid[seg] - t) / w, 0, 1)
                self.arm_flare[k, seg] += pulses.s[i] * amp[k, i] * np.sin(np.pi * x) ** 2
        # centre flare: on a share of pulses the crossing blows out, rising and dying with the pulse
        self.centre = pulses.curve(grid, lambda dt: envelope(dt, cfg['centre_attack'], cfg['centre_decay']), fire)

    @staticmethod
    def _draws(n, rngs, cfg):
        """Per-pulse draws for n pulses (colour cast, flare picks, widths and strengths, centre flare), and the arm noise's
        waves, from three generators in the order they have always been drawn."""
        rng, rng2, rng3 = rngs
        d = {'tint': rng.uniform(0, 1, n), 'arm_freq': rng.uniform(0.5, 1.5, (5, 3)), 'arm_phase': rng.uniform(0, 2 * np.pi, (5, 3)),
             'arm_freq2': rng2.uniform(0.5, 1.5, 3), 'arm_phase2': rng2.uniform(0, 2 * np.pi, 3)}
        # flares: each half-arm fires on a random share of pulses; master right and left (V1's up and down in 9:16)
        # partly share their choices
        shared = rng.uniform(0, 1, n)
        own = rng.uniform(0, 1, (4, n))
        pick = own.copy()
        for k in (0, 2):
            pick[k] = np.where(rng.uniform(0, 1, n) < cfg['arm_pair'], shared, own[k])
        # the other pair (master up and down = 9:16 left and right) shares its choices by arm_pair2
        shared2 = rng2.uniform(0, 1, n)
        for k in (1, 3):
            pick[k] = np.where(rng2.uniform(0, 1, n) < cfg['arm_pair2'], shared2, own[k])
        d['pick'] = pick
        d['width'] = cfg['arm_width'][0] + (cfg['arm_width'][1] - cfg['arm_width'][0]) * rng.uniform(0, 1, (4, n))
        d['amp'] = 0.5 + 0.5 * rng.uniform(0, 1, (4, n))
        d['fire'] = rng3.uniform(0, 1, n) < cfg['centre_rate']
        return d

    def _arm_noise(self, ph, cfg):
        ph = np.atleast_1d(ph)
        n = np.sin(2 * np.pi * self.arm_freq[:, :, None] * cfg['arm_speed'] * ph + self.arm_phase[:, :, None]).mean(1)
        c, c2 = cfg['arm_pair'], cfg['arm_pair2']
        n2 = np.sin(2 * np.pi * self.arm_freq2[:, None] * cfg['arm_speed'] * ph + self.arm_phase2[:, None]).mean(0)
        # arms in master order right, up, left, down; right and left share a common part (V1's up and down in 9:16),
        # up and down another (9:16 left and right)
        return np.stack([c * n[4] + (1 - c) * n[0], c2 * n2 + (1 - c2) * n[1], c * n[4] + (1 - c) * n[2], c2 * n2 + (1 - c2) * n[3]])

    def at(self, t, times, cfg):
        ph = float(np.interp(t, times, self.phase))
        g = np.clip((self._arm_noise(ph, cfg)[:, 0] - self.arm_lo) / np.maximum(self.arm_hi - self.arm_lo, 1e-6), 0, 1)
        flare = np.array([np.interp(t, times, self.arm_flare[k]) for k in range(4)])
        arms = 1 - cfg['arm_vary'] + cfg['arm_vary'] * (cfg['arm_base'] * g + cfg['arm_flare_gain'] * flare)
        i = np.searchsorted(self.pulses.t, t, side='right') - 1
        return {'phase': ph, 'phase_rate': float(np.interp(t, times, self.rate)), 'flare': float(np.interp(t, times, self.flash)),
                'arms': tuple(map(float, arms)), 'tint_c': float(self.pulse_tint[i]) if i >= 0 else 0.5,
                'centre': float(np.interp(t, times, self.centre))}


class Prism:
    """V4's shape states. Each leading pulse starts a new state: a skeleton shape (curtain, fan above or below the horizon,
    pyramid, tilted streak, bare cross) with its own seeded parameters and its own flame phase. A frame dissolves from
    the previous state into the current one over `morph` seconds, then the state holds with a slow creep. Bursts (one
    white frame of straight rays, then a short coloured afterglow) fire on the song's strongest hits."""

    SHAPES = ('curtain', 'fan_up', 'fan_down', 'pyramid', 'streak', 'bare')

    def __init__(self, cfg, pulses, hits_t, hits_s, seed):
        unknown = set(cfg['shapes']) - set(self.SHAPES)
        if unknown or set(cfg['shapes']) != set(self.SHAPES):
            raise ValueError(f'prism.shapes needs exactly the weights {self.SHAPES}')
        w = np.array([cfg['shapes'][k] for k in self.SHAPES], np.float64)
        w /= w.sum()
        draws = lambda rng, m: (rng.choice(len(self.SHAPES), m, p=w), rng.uniform(0, 1, (m, 4)), rng.uniform(0, 1, m))
        beat = draws(np.random.default_rng(seed + 4000), pulses.n_beat + 1)
        voice = draws(np.random.default_rng([seed + 4000, VOICE_STREAM]), pulses.n_voice)
        # state 0 holds from the start, state k from the k-th leading pulse. A state's number (its flame phase, its seed
        # in the shader) and its draws belong to its pulse: beat pulse j -> j + 1, voice pulse m -> n_beat + 1 + m
        self.start = np.concatenate([[0.0], pulses.lead_t])
        self.number = np.concatenate([[0], pulses.lead_draw + 1])
        self.shape, self.par, keep = (np.concatenate([b, v])[self.number] for b, v in zip(beat, voice))
        # the skeleton changes on a share of pulses; on the others only the flame jumps, and how much that shows is
        # the flame's own response
        keep = keep >= cfg['shape_change']
        for k in range(1, len(self.start)):
            if keep[k]:
                self.shape[k], self.par[k] = self.shape[k - 1], self.par[k - 1]
        b = cfg['burst']
        keep = hits_s >= np.percentile(hits_s, b['min_percentile'])
        bt = []
        for t in hits_t[keep]:
            if not bt or t - bt[-1] >= b['min_gap']:
                bt.append(float(t))
        # bursts placed at set times as well (the timeline puts one on the noise burst)
        self.burst_t = np.array(sorted(bt + [float(x) for x in b['extra']]))

    def at(self, t, cfg):
        k = int(np.searchsorted(self.start, t, side='right')) - 1
        t0 = self.start[k]
        a = max(k - 1, 0)
        ta = self.start[a]
        m = float(np.clip((t - t0) / cfg['morph'], 0, 1)) if k > 0 else 1.0
        ph = lambda j, dt: j * cfg['jump'] + cfg['creep'] * dt
        b = cfg['burst']
        i = int(np.searchsorted(self.burst_t, t, side='right')) - 1
        burst, glow, bi = 0.0, 0.0, -1
        if i >= 0:
            dt = t - self.burst_t[i]
            if dt < b['white']:
                burst, bi = 1.0, i
            elif dt < b['white'] + 5 * b['afterglow']:
                glow, bi = float(np.exp(-(dt - b['white']) / b['afterglow'])), i
        na, nb = int(self.number[a]), int(self.number[k])
        return {'state_a': na, 'state_b': nb, 'shape_a': int(self.shape[a]), 'shape_b': int(self.shape[k]),
                'par_a': tuple(map(float, self.par[a])), 'par_b': tuple(map(float, self.par[k])),
                'ph_a': ph(na, t0 - ta), 'ph_b': ph(nb, t - t0), 'morph': m,
                'burst': burst, 'glow': glow, 'burst_index': bi}


class Crystal:
    """V2: a rigid crystalline material seen through a macro lens. Scenes of uneven length (about a bar, a half bar, or a
    long hold) from `start`, every cut on a song pulse, hard cuts. A scene's pieces are laid out once (in the shader, from
    the scene number); only the view and the light change. Per scene: layout (a dark lattice in front, or open), lattice
    placement, the camera (its own ease out of the cut into a travel that never comes to rest, its heading wandering and
    its pace rising and falling), the material's tilted surface (where it crosses the focal plane the shards are sharp),
    the glare's side, how many still streaks, colour, and the softness and fill held from the scene's start. The light: a
    slow drift, a new direction on every pulse (its glints rise in a frame and die over a few), and after half the cuts a
    new direction on every frame for a while, its strength, hold and decay drawn per cut."""

    LAYOUTS = ('lattice', 'open')
    LENGTHS = ('bar', 'half', 'long')

    def __init__(self, cfg, aspect, pulses, seed):
        sc = cfg['scenes']
        if set(sc['layouts']) != set(self.LAYOUTS):
            raise ValueError(f'scenes.layouts needs exactly the weights {self.LAYOUTS}')
        if set(sc['lengths']) != set(self.LENGTHS):
            raise ValueError(f'scenes.lengths needs exactly the weights {self.LENGTHS}')
        # the schedule is made on the beat pulses; a cut on a beat pulse that does not lead moves to the nearest leading
        # pulse (so the voice never changes how many scenes there are or what each draws)
        self.starts = self.schedule(sc, pulses.beat_t, seed)
        on = np.isin(self.starts, pulses.beat_t)
        j = np.clip(np.searchsorted(pulses.lead_t, self.starts[on]), 1, len(pulses.lead_t) - 1)
        lo, hi = pulses.lead_t[j - 1], pulses.lead_t[j]
        self.starts[on] = np.where(self.starts[on] - lo <= hi - self.starts[on], lo, hi)
        if np.any(np.diff(self.starts) <= 0):
            raise ValueError('scenes: moving cuts onto leading pulses put two cuts together')
        n = len(self.starts)
        length = np.diff(np.append(self.starts, self.starts[-1] + sc['bar']))
        rng = np.random.default_rng(seed + 5000)
        w = np.array([sc['layouts'][k] for k in self.LAYOUTS], np.float64)
        self.layout = rng.choice(2, n, p=w / w.sum())
        self.bar_count = rng.integers(sc['bars'][0], sc['bars'][1] + 1, n)
        wide = rng.uniform(0, 1, (n, 6)) < 0.5
        self.bars = np.zeros((n, 6, 4))
        self.bars[:, :, 0] = rng.uniform(-0.5, 0.5, (n, 6)) * aspect
        self.bars[:, :, 1] = np.where(wide, rng.uniform(*sc['bar_wide'], (n, 6)), rng.uniform(*sc['bar_narrow'], (n, 6)))
        self.bars[:, :, 2] = sc['lattice_dark']
        self.band = np.stack([rng.uniform(-0.3, 0.3, n), rng.uniform(*sc['band_width'], n), np.full(n, sc['lattice_dark']),
                              np.full(n, sc['line_width'])], 1)
        # the camera: every scene has its own move and none comes to rest; it eases out of the cut one way, over its own
        # distance and time, into a slow travel another way that lasts until the next cut
        logu = lambda lo, hi: np.exp(rng.uniform(np.log(lo), np.log(hi), n))
        self.travel = np.minimum(logu(*sc['travel_speed']), sc['travel_reach'] / length)
        self.heading = rng.uniform(0, 2 * np.pi, n)
        a = rng.uniform(0, 2 * np.pi, n)
        self.cam_dir = np.stack([np.cos(a), np.sin(a)], 1)
        self.settle = sc['settle'] * rng.uniform(0.0, 1.0, n)
        self.settle_time = logu(*sc['settle_time'])
        # only the fast scenes are slowed: above a speed, part of the excess is taken off (travel, and the ease's start)
        soft = lambda v, knee, keep: np.where(v > knee, knee + (v - knee) * keep, v)
        self.travel = soft(self.travel, *sc['travel_soften'])
        v0 = self.settle / self.settle_time
        self.settle_time = self.settle / np.maximum(soft(v0, *sc['settle_soften']), 1e-9)
        # the travel is not a straight line at a steady speed: its heading wanders and its pace rises and falls, each
        # in three slow waves of their own per scene (row 0 = heading, row 1 = pace)
        rng2 = np.random.default_rng(seed + 5200)
        self.wander_f = np.exp(rng2.uniform(np.log(sc['wander_rate'][0]), np.log(sc['wander_rate'][1]), (n, 2, 3)))
        self.wander_p = rng2.uniform(0, 2 * np.pi, (n, 2, 3))
        self.wander_a = rng2.uniform(0.4, 1.0, (n, 2, 3))
        self.wander_a /= self.wander_a.sum(2, keepdims=True)
        self.burst_gain = np.where(rng.uniform(0, 1, n) < sc['burst_none'], 0.0, rng.uniform(*sc['burst_strength'], n))
        self.burst_hold = rng.uniform(*sc['burst_hold'], n)
        self.burst_decay = rng.uniform(*sc['burst_decay'], n)
        a = rng.uniform(0, 2 * np.pi, n)
        self.surface = np.stack([np.cos(a), np.sin(a), rng.uniform(-0.4, 0.4, n), np.zeros(n)], 1)
        a = rng.uniform(0, 2 * np.pi, n)
        self.glare_dir = np.stack([np.cos(a), np.sin(a)], 1)
        self.streak = np.where(rng.uniform(0, 1, n) < sc['streak_scenes'], rng.uniform(0.5, 1.0, n), 0.0)
        disc = lambda g, m: np.sqrt(g.uniform(0, 1, m))[:, None] * np.stack([np.cos(b := g.uniform(0, 2 * np.pi, m)), np.sin(b)], 1)
        self.pulse_t, self.pulse_s = pulses.t, pulses.s
        lights = np.concatenate([disc(rng, pulses.n_beat), disc(np.random.default_rng([seed + 5000, VOICE_STREAM]), pulses.n_voice)])
        self.pulse_light = lights[pulses.draw] * cfg['crystal']['light_range']
        self.slow_f = rng.uniform(0.7, 1.3, 2)
        self.slow_p = rng.uniform(0, 2 * np.pi, 2)
        self.seed = seed

    @staticmethod
    def schedule(sc, pulse_t, seed):
        """Scene starts: lengths drawn by kind (about a bar, a half bar, or a long hold of several bars), each cut moved to
        the nearest pulse; a half bar is always followed by a bar or a long hold. Redrawn until the first `check` seconds
        hold at least `long_holds` long holds."""
        rng = np.random.default_rng(seed + 5100)
        bar, t0, end = sc['bar'], sc['start'], pulse_t[-1] + 4 * sc['bar']
        w = np.array([sc['lengths'][k] for k in Crystal.LENGTHS], np.float64)
        for _ in range(1000):
            starts, t, holds, short = [t0], t0, 0, False
            while t < end:
                wk = w * np.array([1, 0, 1]) if short else w
                kind = Crystal.LENGTHS[rng.choice(3, p=wk / wk.sum())]
                short = kind == 'half'
                if kind == 'bar':
                    L = bar * rng.uniform(0.8, 1.25)
                elif kind == 'half':
                    L = bar * rng.uniform(0.45, 0.7)
                else:
                    L = bar * rng.uniform(*sc['long_bars'])
                    holds += t < t0 + sc['check']
                after = pulse_t[pulse_t > t + sc['min_scene']]
                t = float(after[np.argmin(np.abs(after - (t + L)))]) if len(after) else t + L
                starts.append(t)
            if holds >= sc['long_holds']:
                return np.array(starts)
        raise ValueError('scenes: no schedule with enough long holds; lower long_holds or raise the long weight')

    def at(self, t, cfg, fps, start_value):
        sc, cr = cfg['scenes'], cfg['crystal']
        k = max(int(np.searchsorted(self.starts, t, side='right')) - 1, 0)
        t0 = float(self.starts[k])
        age = t - t0
        lay = int(self.layout[k])
        # the camera's travel: its velocity integrated over the scene so far (240 steps per second). Before the first
        # scene (the look shown alone before its section) the view holds its starting position.
        ca = max(age, 0.0)
        m = int(np.ceil(ca * 240)) + 1
        a = np.linspace(0.0, ca, m)
        wave = (self.wander_a[k][None] * np.sin(2 * np.pi * self.wander_f[k][None] * a[:, None, None] + self.wander_p[k][None])).sum(2)
        head = self.heading[k] + sc['turn'] * (wave[:, 0] - wave[0, 0])
        pace = sc['pace'][0] + (sc['pace'][1] - sc['pace'][0]) * (0.5 + 0.5 * wave[:, 1])
        vel = self.travel[k] * pace[:, None] * np.stack([np.cos(head), np.sin(head)], 1)
        path = np.trapezoid(vel, a, axis=0) if m > 1 else np.zeros(2)
        cam = self.cam_dir[k] * self.settle[k] * (1 - np.exp(-ca / self.settle_time[k])) + path
        # glints of the last three pulses, each rising and dying with its own envelope
        last = np.searchsorted(self.pulse_t, t, side='right')
        lights, env = [], []
        for q in range(last - 3, last):
            if q < 0:
                lights.append((0.0, 0.0)); env.append(0.0); continue
            lights.append(tuple(map(float, self.pulse_light[q])))
            env.append(float(self.pulse_s[q] * envelope(t - self.pulse_t[q], cr['glint_attack'], cr['glint_decay'])))
        slow = cr['light_range'] * 0.7 * np.sin(2 * np.pi * cr['light_speed'] * self.slow_f * t + self.slow_p)
        h0, h1 = self.burst_hold[k], self.burst_decay[k]
        burst = float(self.burst_gain[k]) * (1.0 if age < h0 else max(0.0, 1.0 - (age - h0) / h1))
        fr = np.random.default_rng([self.seed + 7000, int(np.floor(t * fps))])
        r, b = np.sqrt(fr.uniform()), fr.uniform(0, 2 * np.pi)
        return {'scene': k, 'age': age, 'layout': lay, 'color': float(sc['colors'][k % len(sc['colors'])]),
                'bar_count': int(self.bar_count[k]) if lay == 0 else 0,
                'bars': [tuple(map(float, x)) for x in self.bars[k]],
                'band': tuple(map(float, self.band[k])) if lay == 0 else (0.0, 0.0, 0.0, 0.0),
                'cam': tuple(map(float, cam)), 'surface': tuple(map(float, self.surface[k])),
                'glare_dir': tuple(map(float, self.glare_dir[k])), 'streak': float(self.streak[k]),
                'pulse_light': lights, 'pulse_env': env, 'slow_light': tuple(map(float, slow)),
                'burst': burst, 'burst_light': (float(cr['light_range'] * r * np.cos(b)), float(cr['light_range'] * r * np.sin(b))),
                'fill': start_value('fill', t0), 'blur': start_value('blur', t0)}


class Params:
    def __init__(self, settings):
        self.s = settings
        self.look = active_look(settings)
        f = np.load(ROOT / settings['files']['features'])
        self.rate = int(f['feat_rate'])
        self.t = f['t']
        self.duration = float(f['duration'])
        energy = f['level'].astype(np.float64) ** 2
        self.curves = {}
        for name, cfg in settings['smoothing'].items():
            x = f[cfg.get('source', name)].astype(np.float64)
            if 'weight' in cfg:
                if cfg['weight'] != 'energy':
                    raise ValueError(f'unknown weight {cfg["weight"]!r} for {name}')
                self.curves[name] = smooth_weighted(x, energy, self.rate, cfg['tau'])
            else:
                self.curves[name] = follow(x, self.rate, cfg['attack'], cfg['release'])
        self.norm = {k: float(np.percentile(v, 95)) for k, v in self.curves.items()}
        sil = settings['silence']
        self.silence = silence_intervals(f['level_fast'], self.rate, sil['threshold_db'], sil['min_length'])
        hs = f['hits_s']
        keep = hs >= np.percentile(hs, self.look['flash']['min_percentile'])
        self.flash_t = f['hits_t'][keep]
        self.flash_s = hs[keep] / hs.max()
        self.sections = [(sec['name'], float(sec['start'])) for sec in settings['sections']]
        self.flame = Flame(self.look['flame']) if self.look['generator'] in ('flame', 'prism', 'ribbon') else None
        seed = self.look['flame']['seed'] if self.flame else 0
        self.voice = Voice(settings['voice'], ROOT / settings['files']['voice'], self.t)
        self.pulses = Pulses(self.look['pulse'], f, self.rate, self.duration, seed, self.voice)
        self.drive = Drive(self.look['drive'], self.pulses, self.t, self.rate, seed, f['chord_t'])
        self.prism = (Prism(self.look['prism'], self.pulses, f['hits_t'], f['hits_s'], seed)
                      if self.look['generator'] == 'prism' else None)
        self.crystal = (Crystal(self.look, settings['output']['aspect'], self.pulses, 0)
                        if self.look['generator'] == 'crystal' else None)
        # the voice's level, followed as each bass-layer curve follows the sub, scaled to that curve's mean (in its 95th
        # percentile units) over the time the voice fully leads
        ba, full = self.look['bass'], self.voice.full
        self.voice_curves = {}
        for name in {ba['light_curve'], ba['size_curve']}:
            sm = settings['smoothing'][name]
            v = follow(self.voice.level, self.rate, sm['attack'], sm['release'])
            self.voice_curves[name] = v * (self.curves[name][full].mean() / self.norm[name]) / v[full].mean()

    def value(self, name, t):
        return float(np.interp(t, self.t, self.curves[name]))

    def crystal_start_value(self, name, t0):
        # V2's fill and softness are held for a whole scene from its start; they follow the filter sweep only from `open`
        cr = self.look['crystal']
        o0, o1 = cr['open']
        ramp = min(max((t0 - o0) / (o1 - o0), 0.0), 1.0)
        if name == 'fill':
            return cr['fill_min'] + (1 - cr['fill_min']) * min(self.normed(cr['fill_curve'], t0), 1.0) * ramp
        return cr['blur_min'] + cr['blur_amount'] * self.normed(cr['blur_curve'], t0) * ramp

    def normed(self, name, t):
        return self.value(name, t) / self.norm[name]

    def bass_curve(self, name, t):
        """What the bass layer follows: the bass curve for the beat's share, and the voice's level for the share the
        voice takes over while it leads (at the bass curve's mean)."""
        vw = float(self.voice.w(t)) * (1 - self.voice.beat_share)
        return self.normed(name, t) * (1 - vw) + vw * float(np.interp(t, self.t, self.voice_curves[name]))

    def silent(self, t):
        i = np.searchsorted(self.silence[:, 0], t, side='right') - 1
        return i >= 0 and t < self.silence[i, 1]

    def flash(self, t):
        decay = self.look['flash']['decay']
        lo = np.searchsorted(self.flash_t, t - 8 * decay)
        hi = np.searchsorted(self.flash_t, t, side='right')
        if hi <= lo:
            return 0.0
        dt = t - self.flash_t[lo:hi]
        return float(np.max(self.flash_s[lo:hi] * np.exp(-dt / decay)))

    def flash_ramp(self, t):
        # flash depth grows through a stretch of the song: drive.flash_ramp = [start, end, gain at start, gain at end]
        r0, r1, g0, g1 = self.look['drive']['flash_ramp']
        return g1 if r1 <= r0 else g0 + (g1 - g0) * min(max((t - r0) / (r1 - r0), 0.0), 1.0)

    def frame(self, t, frame_index, fps):
        d = self.at(t)
        d['frame_index'] = int(frame_index)
        d['fps'] = fps
        return d

    def frame_for_index(self, g, fps):
        # a video frame is shown from g/fps to (g+1)/fps; it samples the middle of that interval
        return self.frame((g + 0.5) / fps, g, fps)

    def at(self, t):
        li, fl, dr = self.look['light'], self.look['flash'], self.look['drive']
        flash = self.flash(t)
        drive = self.drive.at(t, self.t, dr)
        flare = drive['flare']
        if not isinstance(dr['centre_flare'], bool):
            raise ValueError('drive.centre_flare must be true or false')
        ba = self.look['bass']
        if not isinstance(ba['bass_layer'], bool):
            raise ValueError('bass.bass_layer must be true or false')
        on = 1.0 if ba['bass_layer'] else 0.0
        centre = drive['centre'] if dr['centre_flare'] else 0.0
        core = li['core_floor'] + li['core_amount'] * self.normed(li['core_curve'], t) ** li['core_contrast']
        steady = li['exposure'] * (li['level_floor'] + li['level_amount'] * self.normed(li['level_curve'], t))
        flash_gain = 1 + fl['exposure_gain'] * flash + dr['flash'] * flare * self.flash_ramp(t)
        bass_gain = 1 + on * ba['light'] * self.bass_curve(ba['light_curve'], t)
        d = {
            't': t,
            'cut': 0.0 if self.silent(t) else 1.0,
            'flash': flash,
            'exposure': steady * flash_gain * bass_gain,
            # kept apart for layered stretches: a layer's light takes the base look's flash instead of its own
            'exposure_steady': steady, 'flash_gain': flash_gain, 'bass_gain': bass_gain,
            # the bass layer: brightness lifts on each bass note (above) and the matter swells with it, then settles
            'swell': 1 + on * ba['size'] * self.bass_curve(ba['size_curve'], t),
            # the core point feeds the streak arms only (never drawn); the centre flare blows the crossing out on chosen pulses
            'core_gain': li['core_gain'] * (1 + dr['centre_gain'] * centre) + fl['core_gain'] * flash,
            'halo_gain': li['halo_gain'] * core,
            'tint': min(dr['tint'] * flare, dr['tint']),
            'centre_matter': dr['centre_matter'] * centre,
            **drive,
        }
        if self.flame:
            d['flame'] = self.flame.at(drive['phase'], self.look['flame'])
        if self.prism:
            d['prism'] = self.prism.at(t, self.look['prism'])
        if self.crystal:
            cr = self.look['crystal']
            d['glare'] = cr['glare_gain'] * min(max((flare - cr['glare_threshold']) / (1 - cr['glare_threshold']), 0.0), 1.0)
            d['crystal'] = self.crystal.at(t, self.look, self.s['output']['fps'], self.crystal_start_value)
        return d
