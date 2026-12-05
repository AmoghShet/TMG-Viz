"""Motion measurements for a clip: how fast the picture changes, whether structure is carried along
(advection) or changes in place, and how the cross arms and core pulse. Usage:
  python motion_study.py CLIP LABEL OUTDIR [--audio]     (CLIP must be portrait 9:16 or 3:4)
"""
import subprocess, sys, numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image

def decode(path, w, h, fps=30, pix='gray'):
    c = 1 if pix == 'gray' else 3
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'fps={fps},scale={w}:{h}', '-f', 'rawvideo',
                          '-pix_fmt', pix, '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, h, w, c).astype(np.float32) / 255
    return a[..., 0] if c == 1 else a

def corr(a, b):
    a = a - a.mean(); b = b - b.mean()
    return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum() + 1e-12))

def phase_shift(a, b, maxd=10):
    win = np.outer(np.hanning(a.shape[0]), np.hanning(a.shape[1]))
    A, B = np.fft.fft2((a - a.mean()) * win), np.fft.fft2((b - b.mean()) * win)
    r = np.fft.ifft2(np.conj(A) * B / (np.abs(A * B) + 1e-9)).real
    r = np.fft.fftshift(r); cy, cx = r.shape[0] // 2, r.shape[1] // 2
    sub = r[cy - maxd:cy + maxd + 1, cx - maxd:cx + maxd + 1]
    iy, ix = np.unravel_index(sub.argmax(), sub.shape)
    return iy - maxd, ix - maxd, float(sub.max())

def main():
    clip, label, out = sys.argv[1], sys.argv[2], sys.argv[3]
    W, H, FPS = 180, 320, 30
    g = decode(clip, W, H, FPS)
    n = len(g); print(f'== {label}: {n} frames at {FPS} fps ({n/FPS:.1f} s)')
    det = np.stack([f - gaussian_filter(f, 8) for f in g])
    # 1. how long structure survives
    for name, arr in (('whole picture', g), ('fine structure', det)):
        row = []
        for k in (1, 3, 6, 15, 30, 60):
            if k < n - 5:
                row.append(f'{k/FPS:.2f}s:{np.mean([corr(arr[i], arr[i+k]) for i in range(0, n-k, 3)]):.2f}')
        print(f'  similarity after a delay ({name}):', '  '.join(row))
    # 2. carried along or changing in place
    dt = 3; th, tw = 64, 60; sp = []; expl = []; vecs = []
    for i in range(0, n - dt, 3):
        for ty in range(0, H - th + 1, th):
            for tx in range(0, W - tw + 1, tw):
                a, b = det[i, ty:ty+th, tx:tx+tw], det[i+dt, ty:ty+th, tx:tx+tw]
                if a.std() < 0.004: continue
                dy, dx, pk = phase_shift(a, b)
                base = ((b - a) ** 2).sum()
                moved = ((b - np.roll(a, (dy, dx), (0, 1))) ** 2).sum()
                sp.append(np.hypot(dy, dx) / (dt / FPS) / H); expl.append(1 - moved / (base + 1e-12)); vecs.append((dy, dx))
    sp, expl, vecs = np.array(sp), np.array(expl), np.array(vecs, float)
    coh = np.hypot(*vecs.mean(0)) / (np.hypot(vecs[:, 0], vecs[:, 1]).mean() + 1e-9)
    print(f'  drift speed, frame-heights per second: median {np.median(sp):.3f}, 90th pct {np.percentile(sp, 90):.3f} ({len(sp)} tiles)')
    print(f'  share of the change explained by sliding the picture: median {np.median(expl):.2f}  (near 0 = changes in place, higher = carried along)')
    print(f'  drift direction agreement across tiles: {coh:.2f}  (0 = every direction, 1 = one direction)')
    print(f'  mean frame-to-frame change: {np.abs(np.diff(g, axis=0)).mean():.4f}')
    # 3. cross arms and core, at higher resolution
    W2, H2 = 360, 640; G = decode(clip, W2, H2, FPS)
    cy, cx = H2 // 2, W2 // 2
    def band(sl_arm, sl_side_a, sl_side_b, axis):
        arm = G[(slice(None),) + sl_arm].mean((1, 2))
        side = 0.5 * (G[(slice(None),) + sl_side_a].mean((1, 2)) + G[(slice(None),) + sl_side_b].mean((1, 2)))
        return arm - side
    r0, r1 = int(0.06 * H2), int(0.38 * H2); c0, c1 = int(0.08 * W2), int(0.46 * W2)
    arms = {
        'up':    band((slice(cy - r1, cy - r0), slice(cx - 1, cx + 2)), (slice(cy - r1, cy - r0), slice(cx - 12, cx - 5)), (slice(cy - r1, cy - r0), slice(cx + 6, cx + 13)), 1),
        'down':  band((slice(cy + r0, cy + r1), slice(cx - 1, cx + 2)), (slice(cy + r0, cy + r1), slice(cx - 12, cx - 5)), (slice(cy + r0, cy + r1), slice(cx + 6, cx + 13)), 1),
        'left':  band((slice(cy - 1, cy + 2), slice(cx - c1, cx - c0)), (slice(cy - 12, cy - 5), slice(cx - c1, cx - c0)), (slice(cy + 6, cy + 13), slice(cx - c1, cx - c0)), 0),
        'right': band((slice(cy - 1, cy + 2), slice(cx + c0, cx + c1)), (slice(cy - 12, cy - 5), slice(cx + c0, cx + c1)), (slice(cy + 6, cy + 13), slice(cx + c0, cx + c1)), 0),
    }
    core = G[:, cy - 6:cy + 7, cx - 6:cx + 7].mean((1, 2)); lum = G.mean((1, 2))
    series = dict(arms, core=core, picture=lum)
    for k, v in arms.items():
        v = np.maximum(v, 0); hi = np.percentile(v, 95) + 1e-9
        print(f'  arm {k:5s}: mean {v.mean():.4f}  swing (5th..95th pct) {np.percentile(v,5):.4f}..{hi:.4f}  variation {v.std()/(v.mean()+1e-9):.2f}  off {np.mean(v < 0.15*hi)*100:.0f}% of frames')
    print(f'  core: 5th..95th pct {np.percentile(core,5):.2f}..{np.percentile(core,95):.2f}, variation {core.std()/core.mean():.2f} | whole picture brightness variation {lum.std()/lum.mean():.2f}')
    A = np.array([np.maximum(arms[k], 0) for k in ('up', 'down', 'left', 'right')])
    print('  do the four arms move together? correlation up-down %.2f, left-right %.2f, vertical-horizontal %.2f' % (
        corr(A[0], A[1]), corr(A[2], A[3]), corr(A[0] + A[1], A[2] + A[3])))
    if '--audio' in sys.argv:
        import librosa
        wav = out + f'/{label}_audio.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', clip, '-vn', '-ac', '1', '-ar', '22050', wav], check=True)
        y, sr = librosa.load(wav, sr=None); hop = sr // FPS
        rms = librosa.feature.rms(y=y, hop_length=hop, frame_length=hop * 2)[0]
        on = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
        m = min(len(rms), n)
        def best(a, b):
            r = [(corr(a[max(0, -k):m - max(0, k)], b[max(0, k):m - max(0, -k)]), k) for k in range(-12, 13)]
            return max(r)
        for k, v in series.items():
            c, lag = best(rms[:m], v[:m]); c2, lag2 = best(on[:m], np.maximum(np.diff(v[:m], prepend=v[0]), 0))
            print(f'  {k:8s} follows loudness: r={c:.2f} at {lag/FPS*1000:+.0f} ms | its jumps follow note onsets: r={c2:.2f} at {lag2/FPS*1000:+.0f} ms')
    np.savez(out + f'/{label}_series.npz', **series)
    # 4. pictures: time-slices (a row and a column of pixels stacked over time) and a strip of consecutive frames
    C = decode(clip, W2, H2, FPS, 'rgb24')
    row = C[:, int(0.42 * H2)]; col = C[:, :, int(0.36 * W2)].transpose(1, 0, 2)
    k = min(n, 390)
    Image.fromarray((np.clip(row[:k] * 1.6, 0, 1) * 255).astype(np.uint8)).resize((W2, k * 2), Image.NEAREST).save(out + f'/{label}_timeslice_row.png')
    Image.fromarray((np.clip(col[:, :k] * 1.6, 0, 1) * 255).astype(np.uint8)).resize((k * 2, H2), Image.NEAREST).save(out + f'/{label}_timeslice_col.png')
    s = min(60, n - 9)
    strip = np.concatenate([C[s + i, int(0.2*H2):int(0.8*H2)] for i in range(8)], 1)
    Image.fromarray((np.clip(strip * 1.4, 0, 1) * 255).astype(np.uint8)).save(out + f'/{label}_consecutive_8_frames.png')

main()
