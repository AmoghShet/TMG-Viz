"""The drawing code shared by live.py and render.py.

A frame is drawn as: begin(frame) -> add_points(n) one or more times -> finish(). Point ids run on from
the previous add_points call, so adding points to a paused frame converges on the final tier's frame.
The active look (timeline.toml [look] active) picks the point generator and all light and lens values.
"""
from pathlib import Path
import json
import math
import numpy as np
import moderngl

from params import active_look

SHADERS = Path(__file__).resolve().parent / 'shaders'
PALETTES = Path(__file__).resolve().parent / 'palettes'
STREAK_TEXELS = 256          # streak buffers hold this many texels per frame height along the streak
STREAK_PASSES = 9
MAX_BATCH = 4_000_000
GENERATORS = {'strings': 'points', 'flame': 'flame', 'prism': 'prism', 'crystal': 'crystal', 'ribbon': 'ribbon'}
CHAOS_USERS = {'flame.vert', 'prism.vert', 'ribbon.vert'}     # vertex shaders that include chaos.glsl
PROGRAMS = {
    'points': ('points.vert', 'points.frag'),
    'flame': ('flame.vert', 'points.frag'),
    'prism': ('prism.vert', 'points.frag'),
    'crystal': ('crystal.vert', 'crystal.frag'),
    'ribbon': ('ribbon.vert', 'points.frag'),
    'resolve': ('quad.vert', 'resolve.frag'),
    'add': ('quad.vert', 'add.frag'),
    'down': ('quad.vert', 'down.frag'),
    'blur': ('quad.vert', 'blur.frag'),
    'streak_down': ('quad.vert', 'streak_down.frag'),
    'streak_pass': ('quad.vert', 'streak_pass.frag'),
    'composite': ('quad.vert', 'composite.frag'),
    'final': ('quad.vert', 'final.frag'),
    'present': ('quad.vert', 'present.frag'),
}


def shader_files():
    return sorted(SHADERS.glob('*.*'))


def streak_weights(length, texels, tail=0.0, tail_length=1.0):
    if length <= 0 or tail_length <= 0:
        raise ValueError('streak and hatch lengths must be > 0 (use the gain to remove them)')
    # pass k spreads light over a width ~sigma_k, so its height falls as 1/sigma_k; weighting by sigma_k gives an
    # arm whose light falls off as exp(-distance / length) (plus a fainter tail over tail_length) instead of 1/distance
    var, w = 0.0, []
    for k in range(STREAK_PASSES):
        var += 4 ** k / 4
        sigma = math.sqrt(var) / texels
        w.append(sigma * ((1 - tail) * math.exp(-sigma / length) + tail * math.exp(-sigma / tail_length)))
    return np.array(w) / sum(w)


class Engine:
    def __init__(self, ctx, settings, width, height):
        self.ctx = ctx
        self.W, self.H = width, height
        self.aspect = width / height
        self.quad = ctx.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], 'f4'))
        self.textures, self.framebuffers = [], []
        self.prog, self.vao = {}, {}
        self.load_shaders()
        self.configure(settings)

    def load_shaders(self):
        common = (SHADERS / 'common.glsl').read_text()
        chaos = (SHADERS / 'chaos.glsl').read_text()
        prog, vao = {}, {}
        for name, (vs, fs) in PROGRAMS.items():
            src = lambda f: '#version 410\n' + common + (chaos if f in CHAOS_USERS else '') + (SHADERS / f).read_text()
            prog[name] = self.ctx.program(vertex_shader=src(vs), fragment_shader=src(fs))
            vao[name] = (self.ctx.vertex_array(prog[name], []) if name in GENERATORS.values()
                         else self.ctx.vertex_array(prog[name], [(self.quad, '2f', 'in_pos')]))
        for v in self.vao.values():
            v.release()
        for p in self.prog.values():
            p.release()
        self.prog, self.vao = prog, vao

    def _tex(self, size, dtype='f2', linear=True):
        t = self.ctx.texture(size, 4, dtype=dtype)
        t.repeat_x = t.repeat_y = False
        t.filter = (moderngl.LINEAR, moderngl.LINEAR) if linear else (moderngl.NEAREST, moderngl.NEAREST)
        self.textures.append(t)
        fb = self.ctx.framebuffer(color_attachments=[t])
        self.framebuffers.append(fb)
        return t, fb

    def _lut(self, rgb):
        data = np.concatenate([rgb, np.ones((len(rgb), 1))], 1).astype('f4').tobytes()
        t = self.ctx.texture((len(rgb), 1), 4, data=data, dtype='f4')
        t.repeat_x = t.repeat_y = False
        self.textures.append(t)
        return t

    def configure(self, settings):
        for t in self.textures:
            t.release()
        for fb in self.framebuffers:
            fb.release()
        self.textures, self.framebuffers = [], []
        self.s = settings
        self.look = active_look(settings)
        if self.look['generator'] not in GENERATORS:
            raise ValueError(f'unknown generator {self.look["generator"]!r}')
        L = self.look['lens']
        W, H = self.W, self.H
        self.accum, _ = self._tex((W, H), 'f4', linear=False)
        self.matter, _ = self._tex((W, H), 'f4', linear=False)
        self.accum_fb = self.ctx.framebuffer(color_attachments=[self.accum, self.matter])
        self.framebuffers.append(self.accum_fb)
        self.scene, self.scene_fb = self._tex((W, H))
        self.comp, self.comp_fb = self._tex((W, H))
        self.tmp, self.tmp_fb = self._tex((W, H))
        self.soft, self.soft_fb = self._tex((W, H))
        self.final, self.final_fb = self._tex((W, H))
        radii = L['bloom']['radii']
        if len(radii) != 3 or len(L['bloom']['gains']) != 3:
            raise ValueError('lens.bloom needs exactly 3 radii and 3 gains')
        self.bloom_plan = []
        for r in radii:
            sigma_full = r * H
            level = max(0, int(math.floor(math.log2(max(sigma_full / 2, 1)))))
            self.bloom_plan.append((level, sigma_full / 2 ** level))
        self.pyramid = [(self.scene, self.scene_fb)]
        for lv in range(1, max(l for l, _ in self.bloom_plan) + 1):
            self.pyramid.append(self._tex((max(1, W >> lv), max(1, H >> lv))))
        self.bloom = []
        for level, _ in self.bloom_plan:
            size = self.pyramid[level][0].size
            self.bloom.append((self._tex(size), self._tex(size)))
        # streaks: long arms from hot areas. hatch: short arms from all light, on a coarse grid along the arm
        st, ha = L['streak'], L['hatch']
        self.arms = {}
        for name, texels, threshold, lengths in (('streak', STREAK_TEXELS, st['threshold'], (st['h_length'], st['v_length'])),
                                                 ('hatch', ha['texels'], 0.0, (ha['h_length'], ha['v_length']))):
            for axis, length in zip(('h', 'v'), lengths):
                size = (round(texels * self.aspect), H) if axis == 'h' else (W, texels)
                self.arms[name, axis] = {'tex': [self._tex(size) for _ in range(3)], 'threshold': threshold,
                                         'weights': (streak_weights(length, texels, st['tail'], st['tail_length'])
                                                     if name == 'streak' else streak_weights(length, texels)),
                                         'dither': ha['dither'] if name == 'hatch' else 0.0}
        stops = np.array(L['ramp']['stops'], np.float64)
        x = np.linspace(0, 1, 256)
        self.ramp = self._lut(np.stack([np.interp(x, stops[:, 0], stops[:, i]) for i in (1, 2, 3)], 1))
        pal = self.look.get('palette')
        colors = np.array(json.loads((PALETTES / f'{pal}.json').read_text())['colors']) if pal else np.ones((256, 3))
        self.palette = self._lut(colors)
        self.warm = tuple(map(float, colors[-8:].mean(0)))
        self.ctx.blend_func = moderngl.ONE, moderngl.ONE

    def release(self):
        for o in self.textures + self.framebuffers + list(self.vao.values()) + list(self.prog.values()) + [self.quad]:
            o.release()
        self.textures, self.framebuffers, self.vao, self.prog = [], [], {}, {}

    @property
    def gpu_bytes(self):
        return sum(t.width * t.height * t.components * {'f1': 1, 'f2': 2, 'f4': 4}[t.dtype] for t in self.textures)

    def points_for(self, points_per_pixel):
        return int(round(points_per_pixel * self.W * self.H))

    def _set(self, prog, **uniforms):
        for k, v in uniforms.items():
            prog[k].value = v

    def _pass(self, name, fb, tex=None, blend=False, **uniforms):
        fb.use()
        prog = self.prog[name]
        for unit, (u, t) in enumerate((tex or {}).items()):
            t.use(unit)
            prog[u].value = unit
        self._set(prog, **uniforms)
        if blend:
            self.ctx.enable(moderngl.BLEND)
        else:
            self.ctx.disable(moderngl.BLEND)
        self.vao[name].render(moderngl.TRIANGLE_STRIP)

    def begin(self, frame):
        self.frame = frame
        self.n_drawn = 0
        self.accum_fb.clear(0, 0, 0, 0)

    def _generator_uniforms(self):
        lk, f = self.look, self.frame
        common = dict(uShutter=lk['shutter'] / f['fps'], uAspect=self.aspect)
        if lk['generator'] == 'strings':
            p = lk['strings']
            return 'points', dict(common, uT=f['t'], uStrings=p['count'], uStringSpan=p['span'], uFlow=p['flow'],
                                  uFlowScale=p['flow_scale'], uFlowSpeed=p['flow_speed'], uSteps=p['flow_steps'],
                                  uFocusBlur=p['focus_blur'])
        if lk['generator'] == 'crystal':
            self.palette.use(0)
            cr, sc, c = lk['crystal'], lk['scenes'], f['crystal']
            return 'crystal', dict(uAspect=self.aspect, uPixH=float(self.H), uScene=c['scene'], uPieces=cr['pieces'],
                                   uSamples=cr['samples'], uFill=c['fill'], uAperture=c['blur'], uCam=c['cam'],
                                   uSurface=c['surface'], uSurfaceShare=cr['surface'], uSurfaceTilt=cr['surface_tilt'],
                                   uSurfaceThick=cr['surface_thick'], uDepth=tuple(cr['depth']), uMargin=cr['margin'],
                                   uCluster=cr['cluster'], uClusters=cr['clusters'], uClusterSize=cr['cluster_size'],
                                   uLength=cr['length'], uLengthSpread=cr['length_spread'], uWidth=tuple(cr['width']),
                                   uNeedle=cr['needle'], uBrightSpread=cr['bright_spread'], uDiffuse=cr['diffuse'],
                                   uGlintWidth=cr['glint_width'], uSlowLight=c['slow_light'], uSlowGain=cr['glint_slow'],
                                   uPulseLight=c['pulse_light'], uPulseEnv=c['pulse_env'], uPulseGain=cr['glint_pulse'],
                                   uBurstLight=c['burst_light'], uBurst=c['burst'], uBurstGain=cr['glint_burst'],
                                   uGlintWhite=cr['glint_white'], uStreak=cr['streaks'] * c['streak'],
                                   uStreakLength=tuple(cr['streak_length']), uStreakBright=cr['streak_bright'],
                                   uGlareShare=cr['glare_share'], uGlare=f['glare'], uGlareDir=c['glare_dir'],
                                   uGlareReach=cr['glare_reach'], uGlareSize=cr['glare_size'], uSpriteMin=cr['sprite_min'],
                                   uSpriteMax=cr['sprite_max'], uBars=c['bars'], uBarCount=c['bar_count'], uBand=c['band'],
                                   uLineGap=sc['line_gap'], uEdge=sc['edge'], uColor=c['color'],
                                   uColorSpread=cr['color_spread'], uPalette=0)
        fl, g = lk['flame'], f['flame']
        self.palette.use(0)
        if lk['generator'] == 'ribbon':
            rb = lk['ribbon']
            return 'ribbon', dict(uAspect=self.aspect, uPhase=f['phase'], uLife=lk['ribbon']['life'], uNX=g['n'], uXW=g['cumw'], uGB=g['GB'], uGF=g['GF'],
                                  uGP=g['GP'], uEvolve=fl['evolve_amount'], uSpread=fl['spread'], uScaleRange=g['range'],
                                  uXV1=g['V1'], uXV2=g['V2'], uXV3=g['V3'], uXC=g['C'], uColorSpeed=fl['color_speed'],
                                  uSoft=fl['soft'], uSoftPow=fl['soft_pow'], uIters=fl['iterations'], uZoom=fl['zoom'],
                                  uCenter=tuple(fl['center']), uRotation=math.radians(fl['rotation']),
                                  uStringPoints=rb['string_points'], uStringLength=rb['string_length'],
                                  uStringSpread=rb['string_spread'], uStringJitter=rb['string_jitter'],
                                  uHazeShare=rb['haze_share'], uHazeBlur=rb['haze_blur'], uLightRadius=rb['light_radius'],
                                  uBrightSpread=rb['bright_spread'], uPalette=0)
        if lk['generator'] == 'prism':
            pr, st = lk['prism'], f['prism']
            return 'prism', dict(uAspect=self.aspect, uNX=g['n'], uXW=g['cumw'], uGB=g['GB'], uGF=g['GF'], uGP=g['GP'],
                                 uEvolve=fl['evolve_amount'], uSpread=fl['spread'], uScaleRange=g['range'], uXV1=g['V1'],
                                 uXV2=g['V2'], uXV3=g['V3'], uXC=g['C'], uColorSpeed=fl['color_speed'], uSoft=fl['soft'],
                                 uSoftPow=fl['soft_pow'], uIters=fl['iterations'],
                                 uStateA=st['state_a'], uStateB=st['state_b'], uShapeA=st['shape_a'], uShapeB=st['shape_b'],
                                 uParA=st['par_a'], uParB=st['par_b'], uPhA=st['ph_a'], uPhB=st['ph_b'], uMorph=st['morph'],
                                 uStringPoints=pr['string_points'], uStringLength=pr['string_length'],
                                 uStringSpread=pr['string_spread'], uStringJitter=pr['string_jitter'],
                                 uSkeleton=pr['skeleton'], uFibre=pr['fibre'], uShapeGain=pr['shape_gain'], uZoom=pr['zoom'], uWander=pr['wander'], uFibreGain=pr['fibre_gain'], uSwell=f['swell'],
                                 uMirror=pr['mirror'], uLightRadius=pr['light_radius'], uBare=pr['bare'],
                                 uBrightSpread=pr['bright_spread'], uHorizonShare=pr['horizon_share'],
                                 uHorizonWidth=pr['horizon_width'], uHorizonThick=pr['horizon_thick'],
                                 uHorizonSparkle=pr['horizon_sparkle'], uBeamShare=pr['beam_share'],
                                 uBeamWidth=pr['beam_width'], uBeamGlow=pr['beam_glow'], uBeamGlowWidth=pr['beam_glow_width'],
                                 uBeamLength=pr['beam_length'], uArms=tuple(f['arms']), uCrossGain=pr['cross_gain'], uBurstShare=pr['burst']['share'],
                                 uBurst=st['burst'], uGlow=st['glow'], uBurstIndex=st['burst_index'],
                                 uBurstLength=pr['burst']['length'], uBurstRays=pr['burst']['rays'],
                                 uBurstFibre=pr['burst']['fibre'], uPalette=0)
        return 'flame', dict(common, uPhase=f['phase'], uPhaseRate=f['phase_rate'], uNX=g['n'], uXW=g['cumw'],
                             uGB=g['GB'], uGF=g['GF'], uGP=g['GP'], uEvolve=fl['evolve_amount'], uSpread=fl['spread'],
                             uScaleRange=g['range'], uXV1=g['V1'], uXV2=g['V2'], uXV3=g['V3'], uXC=g['C'],
                             uColorSpeed=fl['color_speed'], uSoft=fl['soft'], uSoftPow=fl['soft_pow'],
                             uIters=fl['iterations'], uZoom=fl['zoom'], uCenter=tuple(fl['center']),
                             uRotation=math.radians(fl['rotation']), uLife=fl['life'], uFlowSteps=fl['flow_steps'],
                             uFlow=fl['flow'], uFlowScale=fl['flow_scale'], uFlowEvolve=fl['flow_evolve'],
                             uFadePow=fl['fade_pow'], uFlowLarge=fl['flow_large'], uSeamFlow=fl['seam_flow'],
                             uZone=fl['zone'], uZoneScale=fl['zone_scale'], uZoneSpeed=fl['zone_speed'],
                             uZoneContrast=fl['zone_contrast'], uHazeShare=fl['haze_share'], uHazeMin=fl['haze_min'],
                             uHazeMax=fl['haze_max'], uLightRadius=fl['light_radius'], uSeam=g['seam'],
                             uBlurMin=fl['blur_min'], uBlurMax=fl['blur_max'], uBlurPow=fl['blur_pow'],
                             uTintC=f['tint_c'], uTint=f['tint'], uPalette=0)

    @property
    def budget(self):
        # V2's crystal draws a fixed sample set (pieces x samples), the same at every quality tier; other looks: no limit
        lk = self.look
        return lk['crystal']['pieces'] * lk['crystal']['samples'] if lk['generator'] == 'crystal' else math.inf

    def add_points(self, n):
        # V2's crystal is a fixed sample set: it is always drawn whole, whatever point count the tier asks for
        n = int(self.budget - self.n_drawn if self.look['generator'] == 'crystal' else n)
        if n <= 0:
            return
        name, uniforms = self._generator_uniforms()
        prog = self.prog[name]
        self._set(prog, **uniforms)
        self.accum_fb.use()
        self.ctx.enable(moderngl.BLEND | moderngl.PROGRAM_POINT_SIZE)
        while n > 0:
            b = min(n, MAX_BATCH)
            prog['uIdOffset'].value = self.n_drawn
            self.vao[name].render(moderngl.POINTS, vertices=b)
            self.n_drawn += b
            n -= b

    def _arms(self, name):
        for axis in ('h', 'v'):
            arm = self.arms[name, axis]
            (a, a_fb), (b, b_fb), (acc, acc_fb) = arm['tex']
            if axis == 'h':
                step, taps, unit = (1 / self.W, 0), math.ceil(self.W / a.width), (1 / a.width, 0)
            else:
                step, taps, unit = (0, 1 / self.H), math.ceil(self.H / a.height), (0, 1 / a.height)
            # the hatch dither moves with the song's phase: it holds between kicks and re-forms on them
            k = self.frame['phase'] / self.look['lens']['hatch']['step']
            seeds = [(int(math.floor(k)) + i) * 2 + (axis == 'v') for i in (0, 1)]
            # the core point is not in the picture; it only feeds the streak arms, so they have a hot source
            li = self.look['light']
            self._pass('streak_down', a_fb, {'uSrc': self.scene}, uAxisStep=step, uTaps=taps, uThreshold=arm['threshold'],
                       uDither=arm['dither'], uSeed0=seeds[0] * 2654435761 % 2 ** 32, uSeed1=seeds[1] * 2654435761 % 2 ** 32,
                       uSeedMix=k - math.floor(k), uCoreGain=self.frame['core_gain'] * self.frame['cut'] if name == 'streak' else 0.0,
                       uCoreSize=li['core_size'], uAspect=self.aspect)
            acc_fb.clear(0, 0, 0, 0)
            src, dst = (a, a_fb), (b, b_fb)
            for k, w in enumerate(arm['weights']):
                d = 2 ** k / 2
                st = (unit[0] * d, unit[1] * d)
                self._pass('streak_pass', dst[1], {'uSrc': src[0]}, uStep=st, uGain=1.0)
                self._pass('streak_pass', acc_fb, {'uSrc': src[0]}, blend=True, uStep=st, uGain=float(w))
                src, dst = dst, src

    def finish(self):
        self.resolve()
        return self.lens()

    def resolve(self):
        """The drawn points to light (this look's exposure, density curve, palette) in self.scene, before the lens."""
        f, lk = self.frame, self.look
        li = lk['light']
        if self.n_drawn == 0:
            raise RuntimeError('resolve() before any points were added')
        self._pass('resolve', self.scene_fb, {'uAccum': self.accum, 'uMatter': self.matter},
                   uScale=f['exposure'] * self.W * self.H / self.n_drawn, uDensityLog=li['density_log'], uVibrancy=li['vibrancy'], uWarm=self.warm, uHotWarmth=li['hot_warmth'], uHotLevel=li['hot_level'], uCut=f['cut'],
                   uDensity=self.W * self.H / self.n_drawn, uDeRadius=li['de_radius'] * self.H, uDeLevel=li['de_level'],
                   uCoreColor=tuple(li['core_color']), uHaloGain=f['halo_gain'], uHaloSize=li['halo_size'],
                   uCentreMatter=f['centre_matter'], uCentreReach=tuple(lk['drive']['centre_reach']),
                   uCentreLevel=lk['drive']['centre_level'], uCentrePow=lk['drive']['centre_pow'], uAspect=self.aspect)

    def add_light(self, layer, strength):
        """Add another look's resolved light (layer.scene) times strength into this look's, before the lens."""
        self._pass('add', self.scene_fb, {'uSrc': layer.scene}, blend=True, uGain=float(strength))

    def lens(self):
        """This look's lens on whatever light is in self.scene: glow, streaks, hatch, soften, grade, film. The result."""
        f, L = self.frame, self.look['lens']
        for lv in range(1, len(self.pyramid)):
            src = self.pyramid[lv - 1][0]
            self._pass('down', self.pyramid[lv][1], {'uSrc': src}, uTexel=(1 / src.width, 1 / src.height))
        for (level, sigma), ((out, out_fb), (tmp, tmp_fb)) in zip(self.bloom_plan, self.bloom):
            src = self.pyramid[level][0]
            radius = int(math.ceil(3 * sigma))
            self._pass('blur', tmp_fb, {'uSrc': src}, uStep=(1 / src.width, 0), uSigma=sigma, uRadius=radius)
            self._pass('blur', out_fb, {'uSrc': tmp}, uStep=(0, 1 / src.height), uSigma=sigma, uRadius=radius)
        self._arms('streak')
        self._arms('hatch')
        self._pass('composite', self.comp_fb,
                   {'uScene': self.scene, 'uBloom0': self.bloom[0][0][0], 'uBloom1': self.bloom[1][0][0],
                    'uBloom2': self.bloom[2][0][0], 'uStreakH': self.arms['streak', 'h']['tex'][2][0],
                    'uStreakV': self.arms['streak', 'v']['tex'][2][0], 'uHatchH': self.arms['hatch', 'h']['tex'][2][0],
                    'uHatchV': self.arms['hatch', 'v']['tex'][2][0]},
                   uBloomGain=tuple(L['bloom']['gains']), uStreakHGain=L['streak']['h_gain'],
                   uStreakVGain=L['streak']['v_gain'], uHatchGain=L['hatch']['amount'], uArm=f['arms'],
                   uStreakColor=tuple(L['streak']['color']), uStreakTint=L['streak']['tint'])
        sigma = L['soften']['sigma'] * self.H
        radius = int(math.ceil(3 * sigma))
        self._pass('blur', self.tmp_fb, {'uSrc': self.comp}, uStep=(1 / self.W, 0), uSigma=max(sigma, 1e-3), uRadius=radius)
        self._pass('blur', self.soft_fb, {'uSrc': self.tmp}, uStep=(0, 1 / self.H), uSigma=max(sigma, 1e-3), uRadius=radius)
        g, d, h, v, r = L['grain'], L['dust'], L['hairline'], L['vignette'], L['rolloff']
        self._pass('final', self.final_fb, {'uImg': self.soft, 'uRamp': self.ramp},
                   uAspect=self.aspect, uRes=(self.W, self.H), uFrame=int(math.floor(f['phase'] / L['grain']['step'])),
                   uVignette=v['amount'], uVignetteInner=v['inner'], uRollExposure=r['exposure'], uRollWhite=r['white'],
                   uRampAmount=L['ramp']['amount'], uFringe=L['fringe']['amount'],
                   uGrain=g['amount'], uGrainShadow=g['shadow'], uGrainSize=g['size'],
                   uDust=d['amount'], uDustDensity=d['density'], uDustSize=d['size'],
                   uHair=h['amount'], uHairH=h['h_rate'], uHairV=h['v_rate'], uHairWidth=h['width'],
                   uFilm=float(f['cut'] > 0 or self.s['silence']['film_through_cut']))
        return self.final

    def render(self, frame, n_points):
        self.begin(frame)
        self.add_points(n_points)
        return self.finish()

    def read(self):
        a = np.frombuffer(self.final.read(), np.float16).reshape(self.H, self.W, 4)
        return a[::-1, :, :3]
