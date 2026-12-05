"""Reference tools: extract frames, sample a palette, print the scorecard, build side-by-side sheets.

  compare.py extract VIDEO OUT_DIR [--select N,N,...]
  compare.py palette VIDEO OUT.json
  compare.py score PATH [PATH ...]           images (one row each) or videos (one row, incl. motion at 30 fps)
  compare.py side OURS REF OUT [--note TEXT] [--crop x,y,w,h --zoom 2]
  compare.py motion CLIP [CLIP ...] [--out DIR]   portrait (9:16) clips; kick-and-settle, cross arms, core, strips

Motion definitions follow refs/motion_study/{motion_study,holds}.py: 30 fps, fine structure = frame minus its
gaussian blur (sigma 8 px at 180x320); arms = mean of a 3 px line along each half-axis minus the mean beside it,
over 6-38% of the frame from the centre (360x640); an arm is "off" below 15% of its own 95th percentile.

Scorecard definitions are those of viz/dev/ref_metrics.py: frames scaled to 160 px wide, luminance with
Rec.709 weights on the encoded values, near-black = luminance < 0.05, lit = max channel > 0.15 (every 97th
pixel), saturation and hue = HSV of lit pixels, motion = mean |luminance change| between frames at 30 fps.
"""
import argparse
import colorsys
import json
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

LUMA = np.array([0.2126, 0.7152, 0.0722], np.float32)
HUE_NAMES = ['red', 'orange', 'yellow', 'chartreuse', 'green', 'spring', 'cyan', 'azure', 'blue', 'violet', 'magenta', 'rose']


def probe(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate',
                          '-of', 'csv=p=0', str(path)], capture_output=True, text=True, check=True).stdout.strip().split(',')
    num, den = map(int, out[2].split('/'))
    return int(out[0]), int(out[1]), num / den


def video_frames(path, width=160, fps=30):
    W, H, _ = probe(path)
    h = int(round(H * width / W / 2) * 2)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-vf', f'fps={fps},scale={width}:{h}', '-f', 'rawvideo',
                          '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, width, 3).astype(np.float32) / 255


def image_small(path, width=160):
    im = Image.open(path).convert('RGB')
    h = int(round(im.height * width / im.width / 2) * 2)
    return np.asarray(im.resize((width, h), Image.BILINEAR), np.float32) / 255


def metrics(F):
    """F: (n, h, w, 3) in 0-1. Returns the scorecard dict."""
    L = F @ LUMA
    px = F.reshape(-1, 3)[::97]
    lit = px[px.max(1) > 0.15]
    hs = np.array([colorsys.rgb_to_hsv(*c) for c in lit]) if len(lit) else np.zeros((0, 3))
    hh = np.histogram(hs[:, 0] * 360, bins=12, range=(0, 360))[0] if len(hs) else np.zeros(12)
    m = {'mean': float(L.mean()), 'near_black': float((L < 0.05).mean()),
         'sat_lit': float(hs[:, 1].mean()) if len(hs) else 0.0, 'hues': hh / max(hh.sum(), 1)}
    if len(F) > 1:
        m['motion'] = float(np.abs(np.diff(L, axis=0)).mean((1, 2)).mean())
    return m


def fmt(name, m):
    top = np.argsort(m['hues'])[::-1][:3]
    hue = ' '.join(f'{HUE_NAMES[i]} {m["hues"][i] * 100:.0f}%' for i in top)
    mo = f'  motion {m["motion"]:.4f}' if 'motion' in m else ''
    return f'{name}: mean {m["mean"]:.3f}  near-black {m["near_black"] * 100:.0f}%  sat(lit) {m["sat_lit"]:.2f}  hues {hue}{mo}'


def cmd_extract(a):
    a.out.mkdir(parents=True, exist_ok=True)
    vf = [] if not a.select else ['-vf', 'select=' + '+'.join(f'eq(n\\,{n})' for n in a.select.split(',')), '-vsync', '0']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(a.video), *vf, '-q:v', '2', str(a.out / 'f%04d.jpg')], check=True)
    print(f'{len(list(a.out.glob("f*.jpg")))} frames in {a.out}')


def srgb_to_linear(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def arm_chroma(video, cross):
    """Linear chroma of the cross lines' own light: the line minus the mean of the pixels beside it, on frames and
    places where the line clearly stands out."""
    W, H = 360, 640
    F = srgb_to_linear(_decode(video, W, H, pix='rgb24').astype(np.float32) / 255)
    cx, cy = int(cross[0] * W), int(cross[1] * H)
    r0, r1, c0, c1 = int(0.06 * H), int(0.38 * H), int(0.08 * W), int(0.42 * W)
    ex = []
    for ys in (slice(cy - r1, cy - r0), slice(cy + r0, cy + r1)):
        line = F[:, ys, cx - 1:cx + 2].mean(2)
        side = 0.5 * (F[:, ys, cx - 12:cx - 5].mean(2) + F[:, ys, cx + 6:cx + 13].mean(2))
        ex.append((line - side).reshape(-1, 3))
    for xs in (slice(cx - c1, cx - c0), slice(cx + c0, cx + c1)):
        line = F[:, cy - 1:cy + 2, xs].mean(1)
        side = 0.5 * (F[:, cy - 12:cy - 5, xs].mean(1) + F[:, cy + 6:cy + 13, xs].mean(1))
        ex.append((line - side).reshape(-1, 3))
    ex = np.concatenate(ex)
    lum = ex @ LUMA
    strong = ex[(lum > np.percentile(lum, 90)) & (ex.min(1) > 0)]
    return strong.mean(0) / (strong.mean(0) @ LUMA)


def cmd_palette(a):
    F = video_frames(a.video, width=160)
    px = F.reshape(-1, 3)
    mx = px.max(1)
    mid = px[(mx > 0.15) & (mx < 0.85)]
    lin = srgb_to_linear(mid)
    lum = lin @ LUMA
    chroma = lin / lum[:, None]
    hue = np.array([colorsys.rgb_to_hsv(*c)[0] for c in mid[::7]])
    # start the hue ramp in the widest empty hue gap, so neighbouring palette entries are neighbouring hues
    hist = np.histogram(hue, bins=72, range=(0, 1))[0]
    empty = hist < hist.max() * 0.002
    best, run, start = (0, 0), 0, 0
    for i in range(144):
        if empty[i % 72]:
            run += 1
            if run > best[0]:
                best = (run, (i - run + 1) % 72)
        else:
            run = 0
    origin = (best[1] + best[0] / 2) / 72
    hue_all = np.array([colorsys.rgb_to_hsv(*c)[0] for c in mid])
    order = np.argsort((hue_all - origin) % 1.0)
    bins = np.array_split(order, 256)
    colors = np.stack([chroma[b].mean(0) for b in bins])
    k = np.ones(9) / 9
    colors = np.stack([np.convolve(np.pad(colors[:, i], 4, mode='edge'), k, 'valid') for i in range(3)], 1)
    colors /= (colors @ LUMA)[:, None]
    Lall = px @ LUMA
    order_l = np.argsort(Lall)
    ramp = np.stack([px[b].mean(0) for b in np.array_split(order_l, 256)])
    hot = px[(mx > 0.8) & (mx < 0.98)]
    hot_lin = srgb_to_linear(hot)
    hot_chroma = (hot_lin / (hot_lin @ LUMA)[:, None]).mean(0)
    out = {'source': str(a.video), 'frames': int(len(F)), 'pixels_used': int(len(mid)),
           'hot': np.round(hot_chroma, 4).tolist(),
           'arm': np.round(arm_chroma(a.video, a.cross), 4).tolist(),
           'note': 'colors: hue-ordered, frequency-weighted chroma of the reference light (linear RGB, luminance 1). '
                   'ramp: mean display colour per luminance percentile (optional final grade). '
                   'hot: chroma of the brightest unclipped pixels (core colour). '
                   'arm: chroma of the cross lines\' own light (line minus the light beside it), cross centre from --cross.',
           'colors': np.round(colors, 5).tolist(), 'ramp': np.round(ramp, 5).tolist()}
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(out))
    strip = np.concatenate([np.repeat(np.clip(colors / colors.max(1, keepdims=True), 0, 1)[None], 40, 0),
                            np.repeat(ramp[None], 40, 0)], 0)
    Image.fromarray((strip * 255).astype(np.uint8)).resize((768, 80), Image.NEAREST).save(a.out.with_suffix('.png'))
    print(f'{a.out}: {len(mid)} lit pixels from {len(F)} frames; strip {a.out.with_suffix(".png")}')


def cmd_score(a):
    for p in a.paths:
        p = Path(p)
        F = video_frames(p) if p.suffix.lower() in ('.mp4', '.mov') else image_small(p)[None]
        print(fmt(p.name, metrics(F)))


def label(im, text, xy=(6, 4)):
    d = ImageDraw.Draw(im)
    w = 7 * len(text) + 10
    d.rectangle([xy[0] - 4, xy[1] - 2, xy[0] + w, xy[1] + 14], fill=(0, 0, 0))
    d.text(xy, text, fill=(235, 235, 235))
    return im


def cmd_side(a):
    ref = Image.open(a.ref).convert('RGB')
    ours = Image.open(a.ours).convert('RGB').resize(ref.size, Image.LANCZOS)
    if a.crop:
        x, y, w, h = map(int, a.crop.split(','))
        ref = ref.crop((x, y, x + w, y + h)).resize((w * a.zoom, h * a.zoom), Image.NEAREST)
        ours = ours.crop((x, y, x + w, y + h)).resize((w * a.zoom, h * a.zoom), Image.NEAREST)
    sheet = Image.new('RGB', (ref.width * 2 + 8, ref.height + (22 if a.note else 0)), (40, 40, 40))
    sheet.paste(label(ours.copy(), 'ours'), (0, 0))
    sheet.paste(label(ref.copy(), f'reference {Path(a.ref).name}'), (ref.width + 8, 0))
    if a.note:
        ImageDraw.Draw(sheet).text((6, ref.height + 5), a.note, fill=(235, 235, 235))
    sheet.save(a.out)
    for name, im in (('ours', ours), ('ref ', ref)):
        print(fmt(name, metrics(np.asarray(im.resize((160, int(160 * im.height / im.width))), np.float32)[None] / 255)))
    print(a.out)



def _decode(path, w, h, fps=30, pix='gray'):
    c = 1 if pix == 'gray' else 3
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-vf', f'fps={fps},scale={w}:{h}', '-f', 'rawvideo',
                          '-pix_fmt', pix, '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, h, w, c).astype(np.float32) / 255
    return a[..., 0] if c == 1 else a


def _corr(a, b):
    a = a - a.mean()
    b = b - b.mean()
    return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum() + 1e-12))


def _shift(a, b, maxd=10):
    win = np.outer(np.hanning(a.shape[0]), np.hanning(a.shape[1]))
    A, B = np.fft.fft2((a - a.mean()) * win), np.fft.fft2((b - b.mean()) * win)
    r = np.fft.fftshift(np.fft.ifft2(np.conj(A) * B / (np.abs(A * B) + 1e-9)).real)
    cy, cx = r.shape[0] // 2, r.shape[1] // 2
    sub = r[cy - maxd:cy + maxd + 1, cx - maxd:cx + maxd + 1]
    iy, ix = np.unravel_index(sub.argmax(), sub.shape)
    return iy - maxd, ix - maxd


def motion_stats(path, fps=30):
    from scipy.ndimage import gaussian_filter
    W, H = 180, 320
    g = _decode(path, W, H, fps)
    n = len(g)
    det = np.stack([f - gaussian_filter(f, 8) for f in g])
    m = {'frames': n}
    for name, arr in (('whole', g), ('fine', det)):
        m[f'sim_{name}'] = {k: float(np.mean([_corr(arr[i], arr[i + k]) for i in range(0, n - k, 3)]))
                            for k in (1, 3, 6, 15, 30) if k < n - 5}
    c = np.array([_corr(det[i], det[i + 1]) for i in range(n - 1)])
    m['next_median'], m['next_p10'] = float(np.median(c)), float(np.percentile(c, 10))
    m['kick_share'] = float(np.mean(c < 0.90))
    m['hold_median'] = float(np.median(c[c >= np.median(c)]))
    cc = c - c.mean()
    ac = np.correlate(cc, cc, 'full')[len(cc) - 1:]
    ac /= ac[0] + 1e-12
    peaks = [k for k in range(3, 30) if ac[k] > ac[k - 1] and ac[k] >= ac[k + 1] and ac[k] > 0.2]
    m['period_frames'] = peaks[0] if peaks else 0
    m['period_r'] = float(ac[peaks[0]]) if peaks else 0.0
    m['next_first60'] = c[:60]
    sp, expl = [], []
    for i in range(0, n - 3, 3):
        for ty in range(0, H - 63, 64):
            for tx in range(0, W - 59, 60):
                a, b = det[i, ty:ty + 64, tx:tx + 60], det[i + 3, ty:ty + 64, tx:tx + 60]
                if a.std() < 0.004:
                    continue
                dy, dx = _shift(a, b)
                base = ((b - a) ** 2).sum()
                sp.append(np.hypot(dy, dx) / (3 / fps) / H)
                expl.append(1 - ((b - np.roll(a, (dy, dx), (0, 1))) ** 2).sum() / (base + 1e-12))
    m['drift_speed'] = float(np.median(sp)) if sp else 0.0
    m['explained_by_slide'] = float(np.median(expl)) if expl else 0.0
    m['change'] = float(np.abs(np.diff(g, axis=0)).mean())
    W2, H2 = 360, 640
    G = _decode(path, W2, H2, fps)
    cy, cx = H2 // 2, W2 // 2
    r0, r1, c0, c1 = int(0.06 * H2), int(0.38 * H2), int(0.08 * W2), int(0.46 * W2)

    def band(arm, sa, sb):
        return G[(slice(None),) + arm].mean((1, 2)) - 0.5 * (G[(slice(None),) + sa].mean((1, 2)) + G[(slice(None),) + sb].mean((1, 2)))

    arms = {
        'up': band((slice(cy - r1, cy - r0), slice(cx - 1, cx + 2)), (slice(cy - r1, cy - r0), slice(cx - 12, cx - 5)), (slice(cy - r1, cy - r0), slice(cx + 6, cx + 13))),
        'down': band((slice(cy + r0, cy + r1), slice(cx - 1, cx + 2)), (slice(cy + r0, cy + r1), slice(cx - 12, cx - 5)), (slice(cy + r0, cy + r1), slice(cx + 6, cx + 13))),
        'left': band((slice(cy - 1, cy + 2), slice(cx - c1, cx - c0)), (slice(cy - 12, cy - 5), slice(cx - c1, cx - c0)), (slice(cy + 6, cy + 13), slice(cx - c1, cx - c0))),
        'right': band((slice(cy - 1, cy + 2), slice(cx + c0, cx + c1)), (slice(cy - 12, cy - 5), slice(cx + c0, cx + c1)), (slice(cy + 6, cy + 13), slice(cx + c0, cx + c1))),
    }
    m['arms'] = {}
    for k, v in arms.items():
        v = np.maximum(v, 0)
        hi = np.percentile(v, 95) + 1e-9
        m['arms'][k] = {'variation': float(v.std() / (v.mean() + 1e-9)), 'off': float(np.mean(v < 0.15 * hi)), 'mean': float(v.mean())}
    A = np.array([np.maximum(arms[k], 0) for k in ('up', 'down', 'left', 'right')])
    m['arm_corr'] = {'up-down': _corr(A[0], A[1]), 'left-right': _corr(A[2], A[3]), 'vert-horiz': _corr(A[0] + A[1], A[2] + A[3])}
    core = G[:, cy - 6:cy + 7, cx - 6:cx + 7].mean((1, 2))
    lum = G.mean((1, 2))
    m['core_variation'], m['picture_variation'] = float(core.std() / core.mean()), float(lum.std() / lum.mean())
    sr = 22050
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-vn', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                         capture_output=True).stdout
    if pcm:
        y = np.frombuffer(pcm, np.float32)
        hop = sr // fps
        rms = np.sqrt(np.convolve(y ** 2, np.ones(2 * hop) / (2 * hop), 'same')[::hop])
        k = min(len(rms), n)
        best = max((_corr(rms[max(0, -d):k - max(0, d)], core[max(0, d):k - max(0, -d)]), d) for d in range(-12, 13))
        m['core_follows_loudness'] = (best[0], best[1] / fps)
    return m


def motion_pictures(path, label, out, fps=30):
    C = _decode(path, 144, 256, fps, 'rgb24')
    s = 45
    strip = np.concatenate([np.concatenate([C[s + r * 12 + i] for i in range(12)], 1) for r in range(2)], 0)
    Image.fromarray((np.clip(strip * 1.5, 0, 1) * 255).astype(np.uint8)).save(out / f'{label}_24_consecutive_frames.png')
    C = _decode(path, 360, 640, fps, 'rgb24')
    k = min(len(C), 390)
    col = C[:k, :, int(0.36 * 360)].transpose(1, 0, 2)
    Image.fromarray((np.clip(col * 1.6, 0, 1) * 255).astype(np.uint8)).resize((k * 2, 640), Image.NEAREST).save(out / f'{label}_timeslice_col.png')


def cmd_motion(a):
    rows = [(Path(p).stem[:28], motion_stats(p)) for p in a.clips]
    w = 30
    line = lambda name, f: print(f'{name:34s}' + ''.join(f'{f(m):>{w}s}' for _, m in rows))
    print(f'{"":34s}' + ''.join(f'{n:>{w}s}' for n, _ in rows))
    line('frames (30 fps)', lambda m: str(m['frames']))
    for k in (1, 3, 6, 15):
        line(f'fine-structure similarity +{k}f', lambda m, k=k: f'{m["sim_fine"].get(k, float("nan")):.2f}')
    line('fine-structure similarity +0.5s', lambda m: f'{m["sim_fine"].get(15, float("nan")):.2f}')
    line('whole-picture similarity +0.5s', lambda m: f'{m["sim_whole"].get(15, float("nan")):.2f}')
    line('frame-to-next: median / 10th pct', lambda m: f'{m["next_median"]:.3f} / {m["next_p10"]:.3f}')
    line('frame pairs below 0.90 (kicks)', lambda m: f'{m["kick_share"] * 100:.0f}%')
    line('similarity in holds (upper half)', lambda m: f'{m["hold_median"]:.3f}')
    line('repeat period of similarity', lambda m: f'{m["period_frames"]} f (r {m["period_r"]:.2f})' if m['period_frames'] else 'none')
    line('drift speed (heights/s, median)', lambda m: f'{m["drift_speed"]:.3f}')
    line('change explained by sliding', lambda m: f'{m["explained_by_slide"]:.2f}')
    line('mean frame-to-frame change', lambda m: f'{m["change"]:.4f}')
    line('picture brightness variation', lambda m: f'{m["picture_variation"]:.2f}')
    line('core brightness variation', lambda m: f'{m["core_variation"]:.2f}')
    line('core follows loudness (r, lag)', lambda m: (f'{m["core_follows_loudness"][0]:.2f}, {m["core_follows_loudness"][1] * 1000:+.0f} ms'
                                                      if 'core_follows_loudness' in m else 'n/a'))
    for arm in ('up', 'down', 'left', 'right'):
        line(f'arm {arm}: variation / off', lambda m, arm=arm: f'{m["arms"][arm]["variation"]:.2f} / {m["arms"][arm]["off"] * 100:.0f}%')
    for pair in ('up-down', 'left-right', 'vert-horiz'):
        line(f'arms move together: {pair}', lambda m, pair=pair: f'{m["arm_corr"][pair]:.2f}')
    for name, m in rows:
        print(f'{name}: frame-to-next fine similarity, first 60 (x100):', ' '.join(str(int(v * 100)) for v in m['next_first60']))
    if a.out:
        a.out.mkdir(parents=True, exist_ok=True)
        for p in a.clips:
            motion_pictures(p, Path(p).stem[:28], a.out)
        print(f'strips and time-slices in {a.out}')

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('extract'); s.add_argument('video', type=Path); s.add_argument('out', type=Path); s.add_argument('--select')
    s = sub.add_parser('palette'); s.add_argument('video', type=Path); s.add_argument('out', type=Path)
    s.add_argument('--cross', type=lambda v: tuple(map(float, v.split(','))), default=(0.5, 0.5))
    s = sub.add_parser('score'); s.add_argument('paths', nargs='+')
    s = sub.add_parser('motion'); s.add_argument('clips', nargs='+'); s.add_argument('--out', type=Path)
    s = sub.add_parser('side'); s.add_argument('ours'); s.add_argument('ref'); s.add_argument('out')
    s.add_argument('--note'); s.add_argument('--crop'); s.add_argument('--zoom', type=int, default=2)
    a = ap.parse_args()
    {'extract': cmd_extract, 'palette': cmd_palette, 'score': cmd_score, 'side': cmd_side, 'motion': cmd_motion}[a.cmd](a)


if __name__ == '__main__':
    main()
