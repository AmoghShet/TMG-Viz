"""Second pass over the stems: do they add up to the instrumental and the master (and if not, what is left over),
what the drum stem is made of and its pattern per part, the tempo, the notes of the bass and the voices, how the voices
relate, the synth's notes, and the SFX events.
Usage: python stems/deeper.py CACHE_DIR [gain|drums|pitch|synth|sfx|left|bars ...]   (CACHE_DIR holds mono 22.05 kHz copies)"""
import sys
import tomllib
from pathlib import Path
import numpy as np
import soundfile as sf
import librosa
from scipy.signal import resample_poly, stft
from scipy.cluster.vq import kmeans2

ROOT = Path(__file__).resolve().parents[1]
AUDIO = ROOT / 'stems' / 'audio'
CACHE = Path(sys.argv[1])
WHAT = sys.argv[2:] or ['gain', 'drums', 'pitch', 'synth', 'sfx']
SR = 22050
STEMS = {'drums': 'only drums.wav', 'percussion': 'only percussion (near the centre).wav', 'bass': 'only bass.wav',
         'synth': 'Only synth.wav', 'sfx': 'only SFX.wav', 'vocal1': 'vocal track 1.wav', 'vocal2': 'vocal track 2.wav',
         'vocal3': 'vocal track 3.wav', 'vocal4': 'vocal track 4.wav', 'vocal5': 'vocal track 5.wav',
         'instrumental': 'only instrumental.wav'}
INSTR = ['drums', 'percussion', 'bass', 'synth', 'sfx']
VOX = ['vocal1', 'vocal2', 'vocal3', 'vocal4', 'vocal5']
F = np.load(ROOT / 'stems' / 'features.npz')
PARTS, STARTS = list(F['parts_name']), list(F['parts_start'])
ENDS = STARTS[1:] + [248.0]
db = lambda x: 20 * np.log10(np.maximum(x, 1e-9))
rms = lambda x: float(np.sqrt(np.mean(np.asarray(x, np.float64) ** 2)))
mmss = lambda t: f'{int(t // 60)}:{t % 60:04.1f}'
N = int(248.0 * SR)


def mono(name):
    p = CACHE / f'{name}.npy'
    if not p.exists():
        path = AUDIO / STEMS[name] if name in STEMS else tomllib.loads((ROOT / 'viz' / 'timeline.toml').read_text())['files']['song']
        x, sr = sf.read(path, dtype='float32', always_2d=True)
        assert sr == 44100
        y = resample_poly(x.mean(1), 1, 2).astype(np.float32)
        np.save(p, np.pad(y, (0, max(0, N - len(y))))[:N])
    return np.load(p)


def bands_of(x):
    f, _, Z = stft(x, fs=SR, nperseg=4096)
    P = (np.abs(Z) ** 2).sum(1)
    edges = [(20, 60), (60, 250), (250, 2000), (2000, 8000), (8000, 11025)]
    v = np.array([P[(f >= a) & (f < b)].sum() for a, b in edges])
    return v / v.sum()


def gain():
    print('=== do the stems add up?')
    for target_name, names in (('instrumental', INSTR), ('master', ['instrumental'] + VOX), ('master', INSTR + VOX)):
        t = mono(target_name).astype(np.float64)
        A = np.stack([mono(n) for n in names], 1).astype(np.float64)
        s = A.sum(1)
        lag = int(np.argmax(np.correlate(t[SR * 60:SR * 62], s[SR * 60 - 200:SR * 62 + 200], 'valid'))) - 200
        g = np.linalg.lstsq(A.T @ A, A.T @ t, rcond=None)[0]
        r1, rg = t - s, t - A @ g
        w = SR // 10
        m = N // w
        T, S = t[:m * w].reshape(m, w), (A @ g)[:m * w].reshape(m, w)
        a = (T * S).sum(1) / np.maximum((S * S).sum(1), 1e-12)
        rt = T - a[:, None] * S
        print(f'\n{target_name} vs {" + ".join(names)}  (lag {lag} samples at 22.05 kHz)')
        print(f'  left over, stems as exported: {db(rms(r1) / rms(t)):+.1f} dB of the {target_name}')
        print(f'  left over, one best gain per stem: {db(rms(rg) / rms(t)):+.1f} dB;  gains (dB): ' + ', '.join(f'{n} {db(abs(x)):+.1f}' for n, x in zip(names, g)))
        print(f'  left over, plus a free gain every 0.1 s: {db(rms(rt) / rms(t)):+.1f} dB;  that gain ranges {db(np.percentile(a, 5)):+.1f} to {db(np.percentile(a, 95)):+.1f} dB')
        print('  left over per part (dB of the target in that part): ' + ', '.join(f'{p[:10]} {db(rms(rg[int(x * SR):int(y * SR)]) / max(rms(t[int(x * SR):int(y * SR)]), 1e-9)):+.0f}' for p, x, y in zip(PARTS, STARTS, ENDS)))
        print('  left over, spectrum (sub, bass, low-mid, high, air %): ' + ' '.join(f'{v * 100:.0f}' for v in bands_of(rg)) + '   target: ' + ' '.join(f'{v * 100:.0f}' for v in bands_of(t)))
        if target_name == 'instrumental':
            tail = slice(int(226 * SR), N)
            print(f'  after 3:46 (all five stems silent): instrumental {db(rms(t[tail])):.1f} dBFS, stems sum {db(rms(s[tail])):.1f} dBFS')
            e = np.sqrt((t[:m * w].reshape(m, w) ** 2).mean(1)); es = np.sqrt((s[:m * w].reshape(m, w) ** 2).mean(1))
            last = lambda v: np.flatnonzero(db(v) > -70)[-1] / 10
            print(f'  last sound above -70 dBFS: instrumental {mmss(last(e))}, stems sum {mmss(last(es))}')


def tempo(onsets):
    grid = np.arange(126.0, 138.0, 0.002)
    R = np.abs(np.exp(2j * np.pi * onsets[:, None] * 4 * grid[None, :] / 60).mean(0))
    bpm = grid[R.argmax()]
    phase = np.angle(np.exp(2j * np.pi * onsets * 4 * bpm / 60).mean()) / (2 * np.pi)
    return bpm, R.max(), phase * 60 / bpm / 4


def drums():
    print('\n=== the drum stem')
    y = mono('drums')
    hop = 128
    o = librosa.onset.onset_strength(y=y, sr=SR, hop_length=hop)
    on = librosa.onset.onset_detect(onset_envelope=o, sr=SR, hop_length=hop, units='time', backtrack=True, delta=0.1)
    edges = [(20, 80), (80, 250), (250, 1000), (1000, 4000), (4000, 11025)]
    feats, level = [], []
    for t in on:
        seg = y[int(t * SR):int(t * SR) + 2048]
        if len(seg) < 2048:
            seg = np.pad(seg, (0, 2048 - len(seg)))
        P = np.abs(np.fft.rfft(seg * np.hanning(2048))) ** 2
        f = np.fft.rfftfreq(2048, 1 / SR)
        v = np.array([P[(f >= a) & (f < b)].sum() for a, b in edges]) + 1e-12
        feats.append(np.log10(v / v.sum())); level.append(db(rms(seg)))
    feats, level = np.array(feats), np.array(level)
    keep = level > level.max() - 40
    on, feats, level = on[keep], feats[keep], level[keep]
    bpm, R, off = tempo(on)
    print(f'{len(on)} hits; tempo from the hits {bpm:.2f} BPM (grid fit {R:.2f}); beat {60 / bpm:.4f} s, bar {240 / bpm:.3f} s; sixteenth grid offset {off * 1000:+.0f} ms')
    for k in (3, 4):
        cen, lab = kmeans2(feats, k, seed=7, minit='++')
        print(f'  {k} kinds of hit (band shares % <80, 80-250, 250-1k, 1k-4k, >4k Hz | count | median level dBFS):')
        for c in range(k):
            print('    ' + chr(65 + c) + ': ' + ' '.join(f'{v * 100:3.0f}' for v in 10 ** cen[c]) + f' | {int((lab == c).sum())} | {np.median(level[lab == c]):.1f}')
    cen, lab = kmeans2(feats, 3, seed=7, minit='++')
    order = np.argsort([-(10 ** c)[0] for c in cen])
    bar = 240 / bpm
    first = on[0]
    print(f'  bar count at each part start (bar 1 at the first hit, {first:.3f} s): ' + ', '.join(f'{p[:10]} {(s - first) / bar + 1:.2f}' for p, s in zip(PARTS, STARTS)))
    print('  pattern per part: how often each sixteenth of the bar carries a hit of each kind (0-9 = 0-100% of bars)')
    for p, a, b in zip(PARTS, STARTS, ENDS):
        sel = (on >= a) & (on < b)
        nb = max((b - a) / bar, 1e-9)
        if sel.sum() == 0:
            print(f'    {p:17s} no hits'); continue
        step = np.round(((on[sel] - first) % bar) / (bar / 16)).astype(int) % 16
        rows = []
        for c in order:
            h = np.bincount(step[lab[sel] == c], minlength=16) / nb
            rows.append(''.join('.' if v < 0.15 else str(min(9, int(round(v * 9)))) for v in h))
        print(f'    {p:17s} ' + '   '.join(f'{chr(65 + i)} {r}' for i, r in zip(order, rows)) + f'   ({sel.sum()} hits, {sel.sum() / nb:.1f} per bar)')
    np.savez(ROOT / 'stems' / 'drum_hits.npz', t=on, kind=lab, level=level, bpm=bpm, kinds_low_to_high=order)
    for name in ('bass', 'percussion', 'vocal3'):
        ot = F[f'{name}/onsets_t']
        b2, R2, _ = tempo(ot)
        print(f'  {name}: {len(ot)} onsets, best grid {b2:.2f} BPM (fit {R2:.2f})')


def active_mask(name):
    d = db(F[f'{name}/env'])
    return d > max(np.percentile(d, 95) - 40, -60)


def f0_of(name, fmin, fmax, frame):
    p = CACHE / f'{name}_f0.npz'
    if p.exists():
        z = np.load(p); return z['t'], z['f0']
    y = mono(name)
    hop = 512
    f0, flag, prob = librosa.pyin(y, fmin=fmin, fmax=fmax, sr=SR, frame_length=frame, hop_length=hop)
    t = np.arange(len(f0)) * hop / SR
    act = np.interp(t, np.arange(len(active_mask(name))) / 20, active_mask(name)) > 0.5
    f0[~(flag & act)] = np.nan
    np.savez(p, t=t, f0=f0)
    return t, f0


def notes(t, f0, shortest=0.2):
    m = np.round(librosa.hz_to_midi(f0))
    out, i = [], 0
    while i < len(m):
        if np.isnan(m[i]):
            i += 1; continue
        j = i
        while j + 1 < len(m) and m[j + 1] == m[i]:
            j += 1
        if t[j] - t[i] >= shortest:
            out.append((t[i], t[j] - t[i] + t[1], int(m[i])))
        i = j + 1
    return out


def pitch():
    print('\n=== notes')
    t, f0 = f0_of('bass', 30, 220, 4096)
    ns = notes(t, f0)
    v = ~np.isnan(f0)
    print(f'bass: pitched {v.mean() * 100:.0f}% of the song; lowest {librosa.hz_to_note(np.nanpercentile(f0, 2))}, highest {librosa.hz_to_note(np.nanpercentile(f0, 98))}')
    for p, a, b in zip(PARTS, STARTS, ENDS):
        sel = [(s, d, n) for s, d, n in ns if a <= s < b]
        if not sel:
            print(f'  {p:17s} no held notes'); continue
        tot = {}
        for s, d, n in sel:
            tot[n] = tot.get(n, 0) + d
        top = sorted(tot.items(), key=lambda kv: -kv[1])[:5]
        seq = ' '.join(f'{librosa.midi_to_note(n)}({d:.1f})' for s, d, n in sel[:14])
        print(f'  {p:17s} most time on: ' + ', '.join(f'{librosa.midi_to_note(n)} {d:.0f}s' for n, d in top) + f' | median note length {np.median([d for _, d, _ in sel]):.2f} s | starts: {seq}')
    tracks = {}
    for name in VOX:
        t, f0 = f0_of(name, 60, 900, 2048)
        tracks[name] = f0
        v = ~np.isnan(f0)
        if v.sum() < 20:
            print(f'{name}: no stable pitch found'); continue
        pc = np.bincount((np.round(librosa.hz_to_midi(f0[v])) % 12).astype(int), minlength=12) / v.sum()
        names = np.array(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])
        top = np.argsort(-pc)[:5]
        y = mono(name)
        f, _, Z = stft(y, fs=SR, nperseg=4096)
        P = (np.abs(Z) ** 2).sum(1); c = np.cumsum(P) / P.sum()
        print(f'{name}: pitched {v.sum() * 512 / SR:.0f} s; median {librosa.hz_to_note(np.nanmedian(f0))} ({np.nanmedian(f0):.0f} Hz), '
              f'range {librosa.hz_to_note(np.nanpercentile(f0, 5))}-{librosa.hz_to_note(np.nanpercentile(f0, 95))}; notes most sung: '
              + ', '.join(f'{names[i]} {pc[i] * 100:.0f}%' for i in top) + f'; 95% of its energy below {f[np.searchsorted(c, 0.95)]:.0f} Hz, 99% below {f[np.searchsorted(c, 0.99)]:.0f} Hz')
        for p, a, b in zip(PARTS, STARTS, ENDS):
            sel = (t >= a) & (t < b) & v
            if sel.sum() * 512 / SR > 1.0:
                print(f'    {p:17s} pitched {sel.sum() * 512 / SR:5.1f} s, median {librosa.hz_to_note(np.median(f0[sel]))}, range {librosa.hz_to_note(np.percentile(f0[sel], 5))}-{librosa.hz_to_note(np.percentile(f0[sel], 95))}')
    print('how the voices relate where two sound together (interval = second minus first, semitones; envelope match = correlation of loudness at 20 Hz)')
    for a, b in (('vocal1', 'vocal3'), ('vocal2', 'vocal4'), ('vocal1', 'vocal5'), ('vocal1', 'vocal2'), ('vocal3', 'vocal5')):
        both = ~np.isnan(tracks[a]) & ~np.isnan(tracks[b])
        ea, eb = F[f'{a}/env'], F[f'{b}/env']
        ov = active_mask(a) & active_mask(b)
        if ov.sum() < 40:
            print(f'  {a} & {b}: never together'); continue
        line = f'  {a} & {b}: together {ov.sum() / 20:.0f} s, envelope match {np.corrcoef(ea[ov], eb[ov])[0, 1]:+.2f}'
        if both.sum() > 40:
            d = 12 * np.log2(tracks[b][both] / tracks[a][both])
            h = np.bincount(np.round(d).astype(int) + 36, minlength=73)
            top = np.argsort(-h)[:3]
            line += f'; both pitched {both.sum() * 512 / SR:.0f} s, intervals: ' + ', '.join(f'{i - 36:+d} ({h[i] / both.sum() * 100:.0f}%)' for i in top)
            samepitch = np.abs(d) < 0.5
            line += f'; same waveform? correlation of the two signals {np.corrcoef(mono(a), mono(b))[0, 1]:+.2f}'
        print(line)


def synth():
    print('\n=== the synth stem per part')
    y = mono('synth')
    C = librosa.feature.chroma_cqt(y=y, sr=SR, hop_length=2048)
    tc = np.arange(C.shape[1]) * 2048 / SR
    names = np.array(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])
    cen, cr = F['synth/centroid'], float(F['synth/centroid_rate'])
    te = np.arange(len(F['synth/env'])) / 20
    for p, a, b in zip(PARTS, STARTS, ENDS):
        e = (te >= a) & (te < b)
        if db(rms(F['synth/env'][e])) < -60:
            print(f'  {p:17s} silent'); continue
        c = C[:, (tc >= a) & (tc < b)].mean(1); c /= c.max()
        top = np.argsort(-c)[:5]
        k = np.arange(len(cen)) / cr
        q = [np.median(cen[(k >= a + (b - a) * u) & (k < a + (b - a) * (u + 0.25))]) for u in (0, 0.25, 0.5, 0.75)]
        print(f'  {p:17s} level {db(rms(F["synth/env"][e])):6.1f} dBFS | width (side/mid) {db(rms(F["synth/env_side"][e]) / rms(F["synth/env"][e])):+5.1f} dB | brightness by quarter '
              + ' '.join(f'{v:5.0f}' for v in q) + ' Hz | notes: ' + ' '.join(f'{names[i]}{c[i]:.1f}' for i in top))


def sfx():
    print('\n=== SFX events')
    env, side = F['sfx/env'], F['sfx/env_side']
    d = db(env)
    idx = np.flatnonzero(d > -60)
    cuts = np.flatnonzero(np.diff(idx) > 20)
    A = np.concatenate(([idx[0]], idx[cuts + 1])); B = np.concatenate((idx[cuts], [idx[-1]]))
    cen, cr = F['sfx/centroid'], float(F['sfx/centroid_rate'])
    for a, b in zip(A, B):
        ta, tb = a / 20, (b + 1) / 20
        k = np.arange(len(cen)) / cr
        thirds = [np.median(cen[(k >= ta + (tb - ta) * u) & (k <= ta + (tb - ta) * (u + 1 / 3) + 0.05)]) for u in (0, 1 / 3, 2 / 3)]
        pk = a + np.argmax(env[a:b + 1])
        print(f'  {mmss(ta)}-{mmss(tb)} ({tb - ta:.1f} s): loudest {d[pk]:.1f} dBFS at {mmss(pk / 20)}; level start/mid/end {d[a:b + 1][[0, (b - a) // 2, -1]].round(0)}; '
              f'brightness {thirds[0]:.0f} -> {thirds[1]:.0f} -> {thirds[2]:.0f} Hz; width {db(rms(side[a:b + 1]) / rms(env[a:b + 1])):+.1f} dB')

def side(name):
    p = CACHE / f'{name}_side.npy'
    if not p.exists():
        x, sr = sf.read(AUDIO / STEMS[name], dtype='float32', always_2d=True)
        y = resample_poly((x[:, 0] - x[:, 1]) / 2, 1, 2).astype(np.float32)
        np.save(p, np.pad(y, (0, max(0, N - len(y))))[:N])
    return np.load(p)


def left():
    print('\n=== what is in the instrumental but in none of the five instrument stems')
    t = mono('instrumental').astype(np.float64)
    A = np.stack([mono(n) for n in INSTR], 1).astype(np.float64)
    g = np.linalg.lstsq(A.T @ A, A.T @ t, rcond=None)[0]
    r = (t - A @ g).astype(np.float32)
    rs = (side('instrumental').astype(np.float64) - np.stack([side(n) for n in INSTR], 1).astype(np.float64) @ g).astype(np.float32)
    np.save(CACHE / 'leftover.npy', r)
    w = SR // 20
    env = np.sqrt((r[:N // w * w].reshape(-1, w).astype(np.float64) ** 2).mean(1))
    np.save(ROOT / 'stems' / 'leftover_env.npy', env.astype(np.float32))
    o = librosa.onset.onset_strength(y=r, sr=SR, hop_length=256)
    on = librosa.onset.onset_detect(onset_envelope=o, sr=SR, hop_length=256, units='time')
    print(f'whole song: {db(rms(r)):.1f} dBFS (instrumental {db(rms(t)):.1f}); {len(on)} onsets')
    for p, a, b in list(zip(PARTS, STARTS, ENDS)) + [('after 3:46', 226.0, 245.0)]:
        sl = slice(int(a * SR), int(b * SR))
        e = slice(int(a * 20), int(b * 20))
        cc = ' '.join(f'{n[:4]} {np.corrcoef(env[e], F[f"{n}/env"][e])[0, 1]:+.2f}' if F[f"{n}/env"][e].std() > 1e-6 else f'{n[:4]}  --' for n in INSTR)
        print(f'  {p:17s} {db(rms(r[sl])):6.1f} dBFS ({db(rms(r[sl]) / max(rms(t[sl]), 1e-9)):+4.0f} dB of the instrumental) | spectrum ' + ' '.join(f'{v * 100:2.0f}' for v in bands_of(r[sl]))
              + f' | width {db(rms(rs[sl]) / max(rms(r[sl]), 1e-9)):+5.1f} dB | onsets/s {((on >= a) & (on < b)).sum() / (b - a):.1f} | loudness follows: {cc}')
    tail = r[int(226 * SR):int(244 * SR)]
    f0, flag, _ = librosa.pyin(tail, fmin=30, fmax=1000, sr=SR, frame_length=4096, hop_length=1024)
    if flag.sum():
        print(f'  after 3:46: pitched {flag.mean() * 100:.0f}% of the time, median {librosa.hz_to_note(np.nanmedian(f0[flag]))}; level every 3 s: ' + ' '.join(f'{db(rms(tail[i * 3 * SR:(i + 1) * 3 * SR])):.0f}' for i in range(6)))
    C = librosa.feature.chroma_cqt(y=tail, sr=SR, hop_length=2048).mean(1)
    names = np.array(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])
    print('  after 3:46 notes: ' + ' '.join(f'{names[i]}{C[i] / C.max():.1f}' for i in np.argsort(-C)[:6]))
    print('master minus (instrumental + voices, best gains), "calm vocals" only:')
    m = mono('master').astype(np.float64)
    names2 = ['instrumental'] + VOX
    B = np.stack([mono(n) for n in names2], 1).astype(np.float64)
    g2 = np.linalg.lstsq(B.T @ B, B.T @ m, rcond=None)[0]
    r2 = m - B @ g2
    sl = slice(int(STARTS[3] * SR), int(ENDS[3] * SR))
    Bs, ms = B[sl], m[sl]
    g3 = np.linalg.lstsq(Bs.T @ Bs, Bs.T @ ms, rcond=None)[0]
    print(f'  left over {db(rms(r2[sl]) / rms(ms)):+.1f} dB; refit on this part alone: {db(rms(ms - Bs @ g3) / rms(ms)):+.1f} dB with gains ' + ', '.join(f'{n} {db(abs(x)):+.1f}' for n, x in zip(names2, g3)))
    for drop in ('vocal1', 'vocal3'):
        keep = [i for i, n in enumerate(names2) if n != drop]
        g4 = np.linalg.lstsq(Bs[:, keep].T @ Bs[:, keep], Bs[:, keep].T @ ms, rcond=None)[0]
        print(f'  without {drop}: left over {db(rms(ms - Bs[:, keep] @ g4) / rms(ms)):+.1f} dB')
    e2 = np.sqrt((r2[:N // w * w].reshape(-1, w) ** 2).mean(1))[int(STARTS[3] * 20):int(ENDS[3] * 20)]
    print('  left over spectrum ' + ' '.join(f'{v * 100:2.0f}' for v in bands_of(r2[sl].astype(np.float32))) + ' | loudness follows: ' + ' '.join(f'{n} {np.corrcoef(e2, F[f"{n}/env"][int(STARTS[3] * 20):int(ENDS[3] * 20)])[0, 1]:+.2f}' for n in ('vocal1', 'vocal3', 'drums', 'synth', 'bass')))


def bars():
    print('\n=== bar by bar (132 BPM, bar 1 placed so the low drum hit lands on the bar line)')
    z = np.load(ROOT / 'stems' / 'drum_hits.npz')
    on, kind, order = z['t'], z['kind'], z['kinds_low_to_high']
    bar, origin = 240 / 132.0, 0.152
    nb = int((248 - origin) / bar) + 1
    idx = np.floor((on - origin) / bar).astype(int)
    for label, c in zip(('low drum hits ', 'mid drum hits ', 'bright ticks  '), order):
        h = np.bincount(idx[(kind == c) & (idx >= 0)], minlength=nb)[:nb]
        print(f'  {label}' + ''.join('.' if v == 0 else str(min(v, 9)) for v in h))
    for name in ('bass', 'percussion', 'synth', 'vocal1', 'vocal2', 'vocal3', 'vocal4', 'vocal5', 'sfx'):
        env = F[f'{name}/env']
        d = db(env); thr = max(np.percentile(d, 95) - 40, -60)
        lv = [d[int((origin + i * bar) * 20):int((origin + (i + 1) * bar) * 20)] for i in range(nb)]
        print(f'  {name:14s}' + ''.join('.' if len(v) == 0 or (v > thr).mean() < 0.15 else ('o' if (v > thr).mean() < 0.6 else '#') for v in lv))
    print('  bar numbers   ' + ''.join(f'{i + 1:<8d}' for i in range(0, nb, 8)))
    print('  bar-line times: ' + ', '.join(f'bar {n} {mmss(origin + (n - 1) * bar)} ({origin + (n - 1) * bar:.2f} s)' for n in (1, 9, 17, 25, 41, 49, 65, 69, 77, 81, 93, 101, 117, 125)))


for w in WHAT:
    {'gain': gain, 'drums': drums, 'pitch': pitch, 'synth': synth, 'sfx': sfx, 'left': left, 'bars': bars}[w]()
