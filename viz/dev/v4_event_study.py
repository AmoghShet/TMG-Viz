"""V4 events, every frame: where each flare and burst landed, how big, the gaps, how many pulses left nothing, and how
big each re-form was. Events are isolated as (render with events) - (same settings with flares and bursts off), so the
matter underneath is identical. usage: v4_event_study.py SETTINGS_V4_ACTIVE OUT_DIR [T0 T1]"""
import json
import re
import subprocess
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw

VIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(VIZ))
import params as P

st, out = Path(sys.argv[1]), Path(sys.argv[2])
T0, T1 = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else (0.0, 20.0)
out.mkdir(parents=True, exist_ok=True)
s = st.read_text()
i = s.index('[looks.v4.drive]'); j = s.index('\n[', i + 1)
off = s[:i] + re.sub(r'^centre_flare = true', 'centre_flare = false', s[i:j], flags=re.M) + s[j:]
off = re.sub(r'(burst = \{[^}\n]*?)white = [0-9.]+', r'\1white = 0.0', off)
off = re.sub(r'(burst = \{[^}\n]*?)afterglow = [0-9.]+', r'\1afterglow = 0.000001', off)
assert off != s
(out / 'events_off.toml').write_text(off)
for name, path in (('on', st), ('off', out / 'events_off.toml')):
    clip = out / f'clip_{T0:.3f}_{T1:.3f}_720p_9x16.mp4'
    dst = out / f'{name}.mp4'
    if not dst.exists():
        subprocess.run([sys.executable, str(VIZ / 'render.py'), 'clip', str(T0), str(T1), '--both', '--height', '720',
                        '--settings', str(path), '--out', str(out)], check=True, capture_output=True)
        clip.rename(dst)
        (out / clip.name.replace('9x16', '16x9')).unlink()
W, H, FPS = 270, 480, 30


def frames(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-vf', f'scale={W}:{H}:flags=area', '-f', 'rawvideo',
                          '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


lum = lambda f: (f.astype(np.float32) @ np.array([0.2126, 0.7152, 0.0722], np.float32)) / 255
ON, OFF = frames(out / 'on.mp4'), frames(out / 'off.mp4')
LON, LOFF = lum(ON), lum(OFF)
D = np.clip(LON - LOFF, 0, None)
E = np.array([ndi.gaussian_filter(d, 1).clip(0.03, None).sum() - 0.03 * W * H for d in D]) / (W * H)
N = len(D)
prm = P.Params(P.load_settings(st))
dr, n = prm.look['drive'], len(prm.pulses.t)
fire = np.random.default_rng(prm.look['flame']['seed'] + 2000).uniform(0, 1, n) < dr['centre_rate']
inwin = (prm.pulses.t >= T0) & (prm.pulses.t < T1)
pt, ps, pf = prm.pulses.t[inwin], prm.pulses.s[inwin], fire[inwin]
bursts = [b for b in prm.prism.burst_t if T0 <= b < T1]
cy, cx = (H - 1) / 2, (W - 1) / 2
rows = []
for k, (t, strength, f) in enumerate(zip(pt, ps, pf)):
    k0 = max(int(np.ceil((t - T0) * FPS - 0.5)), 0)
    kend = min(N, k0 + 6, int(np.ceil((pt[k + 1] - T0) * FPS - 0.5)) if k + 1 < len(pt) else N)
    if kend <= k0:
        continue
    kp = k0 + int(np.argmax(E[k0:kend]))
    burst = any(0 <= b - t < 0.12 for b in bursts) or any(abs((b - T0) * FPS - kp) < 2 for b in bursts)
    r = dict(t=float(t), strength=float(strength), chosen=bool(f), burst=bool(burst), frame=kp, light=float(E[kp]))
    if r['light'] > 2e-4:
        b = ndi.gaussian_filter(D[kp], 3)
        py, px = np.unravel_index(np.argmax(b), b.shape)
        r.update(dx=float((px - cx) / W), dy=float((cy - py) / W), off=float(np.hypot(px - cx, py - cy) / W))
    # re-form size: mid-size detail change across the pulse (frame before -> two frames after), in the matter render
    a0, a1 = max(k0 - 1, 0), min(k0 + 2, N - 1)
    mid = lambda L: ndi.gaussian_filter(L, 1) - ndi.gaussian_filter(L, 3)
    m0, m1 = mid(LOFF[a0]), mid(LOFF[a1])
    r['reform'] = float(1 - np.corrcoef(m0.ravel(), m1.ravel())[0, 1])
    rows.append(r)
json.dump(rows, open(out / 'events.json', 'w'), indent=1)
calm = np.median([1 - np.corrcoef((ndi.gaussian_filter(LOFF[q], 1) - ndi.gaussian_filter(LOFF[q], 3)).ravel(),
                                  (ndi.gaussian_filter(LOFF[q + 1], 1) - ndi.gaussian_filter(LOFF[q + 1], 3)).ravel())[0, 1]
                  for q in range(0, N - 1, 7)])
fl = [r for r in rows if r['chosen'] and not r['burst']]
vis = [r for r in fl if 'off' in r]
print(f'{T0:g}-{T1:g} s: {len(rows)} pulses; flares: {len(fl)} chosen, {len(vis)} visible, {len(fl) - len(vis)} left nothing; '
      f'light on pulses not chosen (max) {max([r["light"] for r in rows if not r["chosen"] and not r["burst"]] or [0]):.5f}')
if vis:
    v = lambda key: np.array([r[key] for r in vis])
    print(f'flare offset from the crossing, in frame widths: median {np.median(v("off")):.3f}, max {v("off").max():.3f}; '
          f'more than 0.02 off: {(v("off") > 0.02).sum()} of {len(vis)}; right {(v("dx") > 0.01).sum()} left {(v("dx") < -0.01).sum()} '
          f'up {(v("dy") > 0.01).sum()} down {(v("dy") < -0.01).sum()}')
    print(f'flare light: largest / median {v("light").max() / np.median(v("light")):.1f}x, largest / smallest '
          f'{v("light").max() / v("light").min():.0f}x; pulse strength vs flare light r = {np.corrcoef(v("strength"), v("light"))[0, 1]:.2f}')
    g = np.diff(sorted(v('t')))
    print(f'gaps between visible flares: {g.min():.2f}-{g.max():.2f} s, median {np.median(g):.2f} s' if len(g) else 'one visible flare')
for b in bursts:
    rb = [r for r in rows if r['burst']]
    for r in rb:
        print(f'burst at {r["t"]:.2f} s (hit at {b:.2f} s): light {r["light"]:.4f} ({r["light"] / np.median(v("light")) if vis else 0:.1f}x the median flare), '
              f'landed {r.get("off", float("nan")):.3f} frame widths from the crossing (right {r.get("dx", 0):+.3f}, up {r.get("dy", 0):+.3f})')
rf = np.array([r['reform'] for r in rows])
print(f're-forms (mid-size change across each pulse, 1 - correlation): median {np.median(rf):.2f}, 10th-90th pct '
      f'{np.percentile(rf, 10):.2f}-{np.percentile(rf, 90):.2f}; calm frame-to-frame {calm:.2f}; pulses whose re-form is under '
      f'twice the calm change: {(rf < 2 * calm).sum()} of {len(rf)}')
img = Image.new('RGB', (W * 2, H * 2), (10, 10, 10))
img.paste(Image.fromarray(OFF[N // 2]).resize((W * 2, H * 2)), (0, 0))
d = ImageDraw.Draw(img)
for r in vis:
    x, y = (cx + r['dx'] * W) * 2, (cy - r['dy'] * W) * 2
    rad = 3 + 40 * np.sqrt(r['light'] / max(v('light')))
    d.ellipse([x - rad, y - rad, x + rad, y + rad], outline=(255, 220, 80))
for r in rows:
    if r['burst'] and 'off' in r:
        x, y = (cx + r['dx'] * W) * 2, (cy - r['dy'] * W) * 2
        d.rectangle([x - 8, y - 8, x + 8, y + 8], outline=(80, 220, 255))
d.text((6, 6), 'where each visible flare landed (yellow, size = light); bursts (cyan)', fill=(255, 255, 255))
img.save(out / 'where_each_event_landed.png')
print(out / 'where_each_event_landed.png')
