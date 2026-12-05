"""Every-frame study of a clip: how it changes over time, how it moves, how it pulses.

  python study.py CLIP LABEL [--cross CX CY] [--windows T1,T2,...]

Writes numbers to stdout and pictures to ./LABEL/. Speeds are in short-sides of the frame per second.
CX CY (fractions of width and height) switch on the cross-arm measurements.
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.signal import find_peaks
from PIL import Image, ImageDraw
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import rgb_to_hsv, hsv_to_rgb


def probe(path):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', path],
                                  capture_output=True, check=True).stdout)
    v = next(s for s in j['streams'] if s['codec_type'] == 'video')
    num, den = map(int, v['r_frame_rate'].split('/'))
    return int(v['width']), int(v['height']), num / den, any(s['codec_type'] == 'audio' for s in j['streams'])


def size(w, h, short):
    s = short / min(w, h)
    return int(round(w * s / 2) * 2), int(round(h * s / 2) * 2)


def decode(path, w, h, pix):
    c = 1 if pix == 'gray' else 3
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'scale={w}:{h}', '-f', 'rawvideo',
                          '-pix_fmt', pix, '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, h, w, c)
    return a[..., 0] if c == 1 else a


def corr(a, b):
    a = a - a.mean(); b = b - b.mean()
    return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum() + 1e-12))


def shift_between(a, b, maxd):
    win = np.outer(np.hanning(a.shape[0]), np.hanning(a.shape[1]))
    A, B = np.fft.fft2((a - a.mean()) * win), np.fft.fft2((b - b.mean()) * win)
    r = np.fft.fftshift(np.fft.ifft2(np.conj(A) * B / (np.abs(A * B) + 1e-9)).real)
    cy, cx = r.shape[0] // 2, r.shape[1] // 2
    sub = r[cy - maxd:cy + maxd + 1, cx - maxd:cx + maxd + 1]
    iy, ix = np.unravel_index(sub.argmax(), sub.shape)
    def refine(v, i):
        if 0 < i < len(v) - 1:
            d = v[i - 1] - 2 * v[i] + v[i + 1]
            return i + (0.5 * (v[i - 1] - v[i + 1]) / d if abs(d) > 1e-9 else 0.0)
        return float(i)
    return refine(sub[:, ix], iy) - maxd, refine(sub[iy, :], ix) - maxd, float(sub.max())


def period(x, fps, lo=3, hi=150):
    x = np.asarray(x, float)
    x = x - np.convolve(x, np.ones(61) / 61, 'same')
    ac = np.correlate(x, x, 'full')[len(x) - 1:]
    ac = ac / (ac[0] + 1e-12)
    hi = min(hi, len(x) // 2)
    pk, _ = find_peaks(ac[lo:hi])
    if len(pk) == 0:
        return 0.0, 0.0, []
    order = pk[np.argsort(ac[lo:hi][pk])[::-1]][:3]
    return (order[0] + lo) / fps, float(ac[order[0] + lo]), [(round((k + lo) / fps, 3), round(float(ac[k + lo]), 2)) for k in order]


def sheet(rgb, idx, cols, path, fps, gain=1.5):
    h, w = rgb.shape[1:3]
    rows = int(np.ceil(len(idx) / cols))
    im = Image.new('RGB', (cols * w, rows * h))
    dr = ImageDraw.Draw(im)
    for k, i in enumerate(idx):
        t = np.clip(rgb[i].astype(np.float32) * gain, 0, 255).astype(np.uint8)
        x, y = (k % cols) * w, (k // cols) * h
        im.paste(Image.fromarray(t), (x, y))
        dr.text((x + 3, y + 2), f'{i / fps:.2f}', fill=(255, 255, 0))
    im.save(path, quality=88)


def main():
    clip, label = sys.argv[1], sys.argv[2]
    out = Path(label); out.mkdir(exist_ok=True)
    W0, H0, fps, has_audio = probe(clip)
    w, h = size(W0, H0, 180); w2, h2 = size(W0, H0, 360)
    rgb = decode(clip, w, h, 'rgb24'); G2 = decode(clip, w2, h2, 'gray')
    n = len(rgb); short = min(w, h)
    g = (rgb.astype(np.float32) @ np.array([0.2126, 0.7152, 0.0722], np.float32)) / 255
    det = np.stack([f - gaussian_filter(f, 8) for f in g])
    T = np.arange(n) / fps
    print(f'== {label}: {W0}x{H0}, {n} frames at {fps:g} fps ({n / fps:.1f} s), audio: {has_audio}')

    lum = g.mean((1, 2))
    black = (g < 0.05).mean((1, 2))
    sim = np.array([corr(det[i], det[i + 1]) for i in range(n - 1)] + [1.0])
    change = 1 - sim
    sharp = np.array([np.abs(G2[i].astype(np.float32) / 255 - gaussian_filter(G2[i].astype(np.float32) / 255, 1.5)).mean() for i in range(n)]) / (lum + 1e-3)
    sym_lr = np.array([corr(g[i], g[i][:, ::-1]) for i in range(0, n, 3)])
    sym_tb = np.array([corr(g[i], g[i][::-1]) for i in range(0, n, 3)])
    hue = np.zeros(n); sat = np.zeros(n); hue_bins = np.zeros((n, 12))
    for i in range(n):
        hsv = rgb_to_hsv(rgb[i].reshape(-1, 3) / 255.0)
        m = hsv[:, 2] > 0.15
        if m.sum() < 20:
            hue[i] = np.nan; continue
        wgt = hsv[m, 1] * hsv[m, 2]
        ang = hsv[m, 0] * 2 * np.pi
        hue[i] = (np.degrees(np.arctan2((np.sin(ang) * wgt).sum(), (np.cos(ang) * wgt).sum())) + 360) % 360
        sat[i] = hsv[m, 1].mean()
        hue_bins[i] = np.histogram(hsv[m, 0] * 360, bins=12, range=(0, 360), weights=wgt)[0] / (wgt.sum() + 1e-9)

    print('  brightness: mean %.3f, range %.3f..%.3f, variation (std/mean) %.2f | near-black share mean %.2f' % (lum.mean(), lum.min(), lum.max(), lum.std() / lum.mean(), black.mean()))
    print('  frame-to-next similarity of fine structure: median %.3f, 10th pct %.3f, min %.3f' % (np.median(sim[:-1]), np.percentile(sim[:-1], 10), sim[:-1].min()))
    rows = []
    for k in (1, 3, 6, 15, 30, 60, 150):
        if k < n - 5:
            rows.append(f'{k / fps:.2f}s:{np.mean([corr(det[i], det[i + k]) for i in range(0, n - k, 3)]):.2f}')
    print('  fine structure still similar after a delay:', '  '.join(rows))
    for name, x in (('amount of change', change[:-1]), ('brightness', lum), ('sharpness', sharp)):
        p, r, top = period(x, fps)
        print(f'  rhythm of {name}: strongest repeat every {p:.3f} s (r={r:.2f}); candidates {top}')
    lo_c, hi_c = np.percentile(change[:-1], 10), np.percentile(change[:-1], 90)
    print('  change per frame: calm (10th pct) %.3f vs busy (90th pct) %.3f -> contrast x%.1f' % (lo_c, hi_c, hi_c / (lo_c + 1e-6)))
    med = np.median(change[:-1]); mad = 1.4826 * np.median(np.abs(change[:-1] - med))
    thr = max(med + 6 * mad, 0.25)
    ev = np.where(change[:-1] > thr)[0]
    groups = np.split(ev, np.where(np.diff(ev) > 2)[0] + 1) if len(ev) else []
    print(f'  large sudden changes (change > {thr:.2f}): {len(groups)} ->', ', '.join(f'{gp[0] / fps:.2f}s(x{len(gp)},{change[gp].max():.2f})' for gp in groups[:40]))
    print('  sharpness (detail / brightness): mean %.3f, range %.3f..%.3f | saturation of lit pixels mean %.2f' % (sharp.mean(), sharp.min(), sharp.max(), sat[sat > 0].mean()))
    print('  mirror similarity: left-right mean %.2f (range %.2f..%.2f), top-bottom mean %.2f (range %.2f..%.2f)' % (sym_lr.mean(), sym_lr.min(), sym_lr.max(), sym_tb.mean(), sym_tb.min(), sym_tb.max()))
    names = ['red', 'orange', 'yellow', 'lime', 'green', 'spring', 'cyan', 'azure', 'blue', 'violet', 'magenta', 'rose']
    step = max(1, int(round(n / 14)))
    print('  dominant colour through the clip:', '  '.join(f'{i / fps:.1f}s:{names[int(hue_bins[i:i + step].mean(0).argmax())]}' for i in range(0, n, step)))
    hb = hue_bins.argmax(1); swaps = np.sum(hb[1:] != hb[:-1])
    print(f'  dominant-colour changes: {swaps} in {n / fps:.1f} s ({swaps / (n / fps):.1f} per second)')

    # movement: per-tile displacement over 3 frames
    dt = 3; ts = 60; maxd = 14; vec = []; expl = []
    for i in range(0, n - dt, 2):
        for ty in range(0, h - ts + 1, ts):
            for tx in range(0, w - ts + 1, ts):
                a, b = det[i, ty:ty + ts, tx:tx + ts], det[i + dt, ty:ty + ts, tx:tx + ts]
                if a.std() < 0.004:
                    continue
                dy, dx, pk = shift_between(a, b, maxd)
                if pk < 0.05:
                    continue
                base = ((b - a) ** 2).sum()
                moved = ((b - np.roll(a, (int(round(dy)), int(round(dx))), (0, 1))) ** 2).sum()
                vec.append((dy, dx)); expl.append(1 - moved / (base + 1e-12))
    vec = np.array(vec); expl = np.array(expl)
    sp = np.hypot(vec[:, 0], vec[:, 1]) / (dt / fps) / short
    mv = np.hypot(vec[:, 0], vec[:, 1]) > 0.75
    net = vec[mv].mean(0) / (dt / fps) / short if mv.any() else np.zeros(2)
    coh = np.hypot(*vec[mv].mean(0)) / (np.hypot(vec[mv, 0], vec[mv, 1]).mean() + 1e-9) if mv.any() else 0
    ang = np.degrees(np.arctan2(vec[mv, 0], vec[mv, 1]))  # 0 = right, 90 = down
    d4 = [np.mean((ang > -45) & (ang <= 45)), np.mean((ang > 45) & (ang <= 135)), np.mean((ang > 135) | (ang <= -135)), np.mean((ang > -135) & (ang <= -45))] if mv.any() else [0] * 4
    print(f'  movement ({len(vec)} tile measurements, {mv.mean() * 100:.0f}% moving): speed median {np.median(sp):.3f}, 90th pct {np.percentile(sp, 90):.3f} short-sides/s')
    print('  direction of moving tiles: right %.0f%%, down %.0f%%, left %.0f%%, up %.0f%% | net drift (x right, y down) %.3f, %.3f short-sides/s | agreement %.2f' % (d4[0] * 100, d4[1] * 100, d4[2] * 100, d4[3] * 100, net[1], net[0], coh))
    print('  share of change explained by sliding: median %.2f (near 0 = changes in place; near 1 = carried along)' % np.median(expl))

    series = dict(t=T, lum=lum, change=change, sharp=sharp, hue=hue, sat=sat, black=black)
    if '--cross' in sys.argv:
        k = sys.argv.index('--cross'); fx, fy = float(sys.argv[k + 1]), float(sys.argv[k + 2])
        G = G2.astype(np.float32) / 255; cy, cx = int(fy * h2), int(fx * w2)
        r0, r1 = int(0.06 * h2), int(0.38 * h2); c0, c1 = int(0.08 * w2), int(0.42 * w2)
        def excess(arm, s1, s2):
            return np.maximum(G[(slice(None),) + arm].mean((1, 2)) - 0.5 * (G[(slice(None),) + s1].mean((1, 2)) + G[(slice(None),) + s2].mean((1, 2))), 0)
        V = lambda ys: excess((ys, slice(cx - 1, cx + 2)), (ys, slice(cx - 12, cx - 5)), (ys, slice(cx + 6, cx + 13)))
        Hh = lambda xs: excess((slice(cy - 1, cy + 2), xs), (slice(cy - 12, cy - 5), xs), (slice(cy + 6, cy + 13), xs))
        arms = {'up': V(slice(max(cy - r1, 0), cy - r0)), 'down': V(slice(cy + r0, min(cy + r1, h2))),
                'left': Hh(slice(max(cx - c1, 0), cx - c0)), 'right': Hh(slice(cx + c0, min(cx + c1, w2)))}
        core = G[:, cy - 6:cy + 7, cx - 6:cx + 7].mean((1, 2))
        for name, v in arms.items():
            hi = np.percentile(v, 95) + 1e-9
            p, r, _ = period(v, fps)
            print(f'  cross arm {name:5s}: mean {v.mean():.4f}, 5th..95th pct {np.percentile(v, 5):.4f}..{hi:.4f}, variation {v.std() / (v.mean() + 1e-9):.2f}, absent {np.mean(v < 0.15 * hi) * 100:.0f}% of frames, repeat {p:.2f}s (r={r:.2f})')
            series['arm_' + name] = v
        print('  core: 5th..95th pct %.2f..%.2f, variation %.2f' % (np.percentile(core, 5), np.percentile(core, 95), core.std() / core.mean()))
        print('  arms together? up-down r=%.2f, left-right r=%.2f, vertical-horizontal r=%.2f, arms-core r=%.2f' % (
            corr(arms['up'], arms['down']), corr(arms['left'], arms['right']), corr(arms['up'] + arms['down'], arms['left'] + arms['right']), corr(sum(arms.values()), core)))
        series['core'] = core

    rms = None
    if has_audio:
        import librosa
        wav = str(out / 'audio.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', clip, '-vn', '-ac', '1', '-ar', '22050', wav], check=True)
        y, sr = librosa.load(wav, sr=None); hop = int(round(sr / fps))
        rms = librosa.feature.rms(y=y, hop_length=hop, frame_length=hop * 2)[0]
        on = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
        tempo = float(np.atleast_1d(librosa.feature.tempo(y=y, sr=sr))[0])
        m = min(len(rms), n)
        def best(a, b):
            return max((corr(a[max(0, -k):m - max(0, k)], b[max(0, k):m - max(0, -k)]), k) for k in range(-15, 16))
        print(f'  audio tempo about {tempo:.0f} BPM (beat {60 / tempo:.3f} s, eighth note {30 / tempo:.3f} s)')
        for name in [k for k in series if k not in ('t', 'hue', 'sat', 'black')]:
            v = series[name][:m]
            c, lag = best(rms[:m], v); c2, lag2 = best(on[:m], np.maximum(np.diff(v, prepend=v[0]), 0))
            print(f'    {name:10s} vs loudness r={c:+.2f} at {lag / fps * 1000:+.0f} ms | its rises vs note onsets r={c2:+.2f} at {lag2 / fps * 1000:+.0f} ms')
        Path(wav).unlink()
    np.savez(out / 'series.npz', **series)

    fig, ax = plt.subplots(6, 1, figsize=(26, 15), sharex=True)
    ax[0].plot(T, lum, 'k', lw=0.7); ax[0].set_ylabel('brightness')
    if rms is not None:
        a2 = ax[0].twinx(); a2.plot(np.arange(len(rms)) / fps, rms, 'r', lw=0.5, alpha=0.6); a2.set_ylabel('audio loudness', color='r')
    ax[1].plot(T, change, 'b', lw=0.6); ax[1].set_ylabel('change to next frame'); ax[1].set_ylim(0, min(1, change.max() * 1.05))
    ax[2].plot(T, sharp, 'g', lw=0.7); ax[2].set_ylabel('sharpness')
    ok = ~np.isnan(hue)
    ax[3].scatter(T[ok], hue[ok], c=hsv_to_rgb(np.stack([hue[ok] / 360, np.ones(ok.sum()), np.ones(ok.sum())], 1)), s=4); ax[3].set_ylabel('dominant hue (deg)'); ax[3].set_ylim(0, 360)
    ax[4].plot(T, black, 'gray', lw=0.7); ax[4].set_ylabel('near-black share')
    for k, c in (('arm_up', 'tab:blue'), ('arm_down', 'tab:cyan'), ('arm_left', 'tab:orange'), ('arm_right', 'tab:red'), ('core', 'k')):
        if k in series:
            ax[5].plot(T, series[k] / (np.percentile(series[k], 99) + 1e-9), c, lw=0.6, label=k)
    if 'core' in series:
        ax[5].legend(loc='upper right', ncol=5); ax[5].set_ylabel('cross arms and core')
    else:
        ax[5].plot(T[::3], sym_lr, 'm', lw=0.7, label='left-right'); ax[5].plot(T[::3], sym_tb, 'c', lw=0.7, label='top-bottom'); ax[5].legend(); ax[5].set_ylabel('mirror similarity')
    ax[5].set_xlabel('seconds'); ax[0].set_title(f'{label}: every frame')
    for a in ax:
        a.grid(alpha=0.3); a.set_xlim(0, n / fps)
    fig.tight_layout(); fig.savefig(out / 'metrics.png', dpi=80); plt.close(fig)

    gain = 1.5
    Image.fromarray(np.clip(rgb[:, int(0.42 * h)].astype(np.float32) * gain, 0, 255).astype(np.uint8)).save(out / 'timeslice_row_time_down.png')
    Image.fromarray(np.clip(rgb[:, :, int(0.36 * w)].transpose(1, 0, 2).astype(np.float32) * gain, 0, 255).astype(np.uint8)).save(out / 'timeslice_col_time_right.png')
    cols = 12 if w < h else 8
    step = max(1, int(np.ceil(n / (cols * 14))))
    sheet(rgb[:, ::2, ::2], list(range(0, n, step)), cols * 2, out / f'overview_every_{step}_frames.jpg', fps)
    win = [float(x) for x in sys.argv[sys.argv.index('--windows') + 1].split(',')] if '--windows' in sys.argv else []
    if not win:
        win = sorted({round(max(gp[0] / fps - 0.5, 0), 1) for gp in sorted(groups, key=lambda q: -change[q].max())[:2]} | {round(n / fps * 0.3, 1), round(n / fps * 0.7, 1)})
    for t0 in win:
        i0 = int(t0 * fps); idx = list(range(i0, min(i0 + cols * 4, n)))
        sheet(rgb, idx, cols, out / f'frames_{t0:06.2f}s_x{len(idx)}.jpg', fps)
    print('  pictures:', ', '.join(sorted(p.name for p in out.iterdir() if p.suffix in ('.png', '.jpg'))))


if __name__ == '__main__':
    main()
