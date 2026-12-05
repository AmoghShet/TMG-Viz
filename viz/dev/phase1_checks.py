"""Phase 1 proofs: stateless frames, clip frame = still, resolution independence, refine convergence,
every lens stage present, contact sheets of the 10 s export.

usage: phase1_checks.py T CLIP_16x9.mp4 CLIP_9x16.mp4 CLIP_START DUMPED_FRAME_INDEX
"""
import copy
import hashlib
import subprocess
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

VIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(VIZ))
import params as P
import render as R
from engine import Engine

OUT = P.ROOT / 'out' / 'phase1'
PY = sys.executable
T = float(sys.argv[1])
clip_l, clip_p = Path(sys.argv[2]), Path(sys.argv[3])
clip_start, dumped = float(sys.argv[4]), int(sys.argv[5])
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16]


def head(s):
    print(f'\n=== {s} ===', flush=True)


def run(*args):
    r = subprocess.run([PY, str(VIZ / 'render.py'), *args], capture_output=True, text=True, check=True)
    return r.stdout


def label(img, text):
    im = Image.fromarray(img) if isinstance(img, np.ndarray) else img
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 8 * len(text) + 10, 18], fill=(0, 0, 0))
    d.text((5, 3), text, fill=(255, 255, 255))
    return im


head('Stateless: the same still rendered twice, in two separate processes')
for k in (1, 2):
    run('still', str(T), '--both', '--npy', '--out', str(OUT / f'determinism_run{k}'))
stem = f'still_{T:.3f}_1080p'
for suf in ('_16x9.png', '_9x16.png', '.npy'):
    a, b = OUT / 'determinism_run1' / (stem + suf), OUT / 'determinism_run2' / (stem + suf)
    print(f'{stem + suf}: run1 {sha(a)}  run2 {sha(b)}  byte-identical: {a.read_bytes() == b.read_bytes()}')

head(f'Clip frame {dumped} (rendered inside the clip) vs the still for the same time')
fps = 60
g = round(clip_start * fps) + dumped
print(f'clip starts at frame {round(clip_start * fps)}; frame {dumped} = global frame {g}; still at T={T} = frame {round(T * fps)}')
if g != round(T * fps):
    raise SystemExit('T does not match the dumped clip frame')
cstem = OUT / f'clip_{clip_start:.3f}_{clip_start + 10:.3f}_1080p_frame{dumped}'
still = np.load(OUT / 'determinism_run1' / f'{stem}.npy')
cl = np.load(f'{cstem}.npy')
print(f'float frame identical: {np.array_equal(still, cl)}; 8-bit PNG identical: '
      f'{Path(f"{cstem}.png").read_bytes() == (OUT / "determinism_run1" / (stem + "_16x9.png")).read_bytes()}')
dec = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(clip_l), '-vf', f'select=eq(n\\,{dumped})', '-frames:v', '1',
                      '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
dec = np.frombuffer(dec, np.uint8).reshape(1080, 1920, 3).astype(np.float64)
ref = R.to_u8(still).astype(np.float64)
mse = ((dec - ref) ** 2).mean()
print(f'decoded HEVC frame {dumped} vs still: PSNR {10 * np.log10(255 ** 2 / mse):.1f} dB, '
      f'mean {dec.mean() / 255:.4f} vs {ref.mean() / 255:.4f} (difference is encoding only)')

head('Resolution independence: the same moment at 960x540 and 1920x1080')
run('still', str(T), '--height', '540', '--npy', '--out', str(OUT / 'resolution'))
run('still', str(T), '--height', '1080', '--npy', '--out', str(OUT / 'resolution'))
lo = np.load(OUT / 'resolution' / f'still_{T:.3f}_540p.npy').astype(np.float64)
hi = np.load(OUT / 'resolution' / f'still_{T:.3f}_1080p.npy').astype(np.float64)
hi_down = hi.reshape(540, 2, 960, 2, 3).mean((1, 3))
print(f'mean brightness (display values 0-1): 540p {lo.mean():.4f}, 1080p {hi.mean():.4f}, ratio {lo.mean() / hi.mean():.4f}')


def blur(a, s):
    from scipy.ndimage import gaussian_filter
    return gaussian_filter(a.mean(2), s)


for s in (1, 3):
    c = np.corrcoef(blur(lo, s).ravel(), blur(hi_down, s).ravel())[0, 1]
    print(f'correlation of 540p with 1080p downscaled to 540p, both blurred sigma {s} px: {c:.4f}')
print(f'share of near-black pixels (<0.1): 540p {(lo.mean(2) < 0.1).mean():.3f}, 1080p downscaled {(hi_down.mean(2) < 0.1).mean():.3f}')
side = np.concatenate([np.repeat(np.repeat(R.to_u8(lo), 2, 0), 2, 1), R.to_u8(hi)], 1)
label(side, '960x540 (pixels doubled)  |  1920x1080').save(OUT / 'resolution_540_vs_1080.png')
print(OUT / 'resolution_540_vs_1080.png')

head('Pause-to-refine converges on the final tier (live render size 1280x720)')
import moderngl
s = P.load_settings(VIZ / 'timeline.toml')
prm = P.Params(s)
ctx = moderngl.create_standalone_context(require=410)
W, H = R.frame_size(s, s['quality']['live']['height'])
e = Engine(ctx, s, W, H)
n_live = e.points_for(s['quality']['live']['points_per_pixel'])
n_final = e.points_for(s['quality']['final']['points_per_pixel'])
frame = prm.frame_for_index(round(T * fps), fps)
e.begin(frame)
e.add_points(16 * n_final)
e.finish()
dense = e.read().astype(np.float64)
e.render(frame, n_final)
final720 = e.read().astype(np.float64)
e.begin(frame)
imgs = []
while e.n_drawn < n_final:
    e.add_points(n_live)
    e.finish()
    imgs.append((e.n_drawn, e.read().astype(np.float64)))
rms = lambda a, b: np.sqrt(((a - b) ** 2).mean())
print(f'live tier {n_live} points, final tier {n_final} points at {W}x{H}; dense reference = 16x final ({16 * n_final} points)')
print(f'{"points":>10s} {"rms vs final":>13s} {"rms vs dense":>13s}')
for n, im in imgs:
    print(f'{n:10d} {rms(im, final720):13.5f} {rms(im, dense):13.5f}')
print(f'{"final":>10s} {0.0:13.5f} {rms(final720, dense):13.5f}')
print(f'last refine pass identical to the final-tier frame: {np.array_equal(imgs[-1][1], final720)}')
y0, x0 = H // 2 - 150, W // 2 - 200
tiles = [label(R.to_u8(im[y0:y0 + 300, x0:x0 + 400]), f'{n / 1e6:.2f}M pts') for n, im in imgs]
tiles.append(label(R.to_u8(dense[y0:y0 + 300, x0:x0 + 400]), f'dense {16 * n_final / 1e6:.1f}M'))
strip = Image.new('RGB', (400 * len(tiles), 300))
for i, t in enumerate(tiles):
    strip.paste(t, (400 * i, 0))
strip.save(OUT / 'refine_convergence.png')
print(OUT / 'refine_convergence.png')

head('Every lens and film stage present: frame with one stage switched off at a time (720p)')
offs = [('all on', []), ('bloom off', [('bloom', 'gains', [0, 0, 0])]),
        ('streaks off', [('streak', 'h_gain', 0), ('streak', 'v_gain', 0)]), ('fringe off', [('fringe', 'amount', 0)]),
        ('soften off', [('soften', 'sigma', 0)]), ('vignette off', [('vignette', 'amount', 0)]),
        ('roll-off white off', [('rolloff', 'white', 0)]), ('ramp off', [('ramp', 'amount', 0)]),
        ('grain off', [('grain', 'amount', 0)]), ('dust off', [('dust', 'amount', 0)]),
        ('hairlines off', [('hairline', 'amount', 0)])]
base = None
tiles = []
for name, changes in offs:
    s2 = copy.deepcopy(s)
    for sec, key, val in changes:
        s2['lens'][sec][key] = val
    e.configure(s2)
    e.render(frame, n_final)
    im = e.read().astype(np.float64)
    if base is None:
        base = im
        tiles.append(label(R.to_u8(im), name))
        print(f'{name:20s} mean {im.mean():.4f}')
        continue
    d = np.abs(im - base)
    print(f'{name:20s} mean {im.mean():.4f}  changed pixels {np.mean(d.max(2) > 1 / 1023) * 100:5.1f}%  '
          f'mean |diff| {d.mean():.5f}  max {d.max():.3f}')
    tiles.append(label(R.to_u8(np.clip(d * 8, 0, 1)), f'{name}: |diff| x8'))
cols = 4
rows = (len(tiles) + cols - 1) // cols
sheet = Image.new('RGB', (cols * 640, rows * 360))
for i, t in enumerate(tiles):
    sheet.paste(t.resize((640, 360), Image.BILINEAR), ((i % cols) * 640, (i // cols) * 360))
sheet.save(OUT / 'lens_stages.png')
print(OUT / 'lens_stages.png')

head('Contact sheets of the 10 s export (one frame per second)')
for clip, tile, w in ((clip_l, '5x2', 384), (clip_p, '10x1', 192)):
    out = OUT / f'{clip.stem}_contact.jpg'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(clip), '-vf', f'fps=1,scale={w}:-1,tile={tile}',
                    '-frames:v', '1', '-q:v', '3', str(out)], check=True)
    print(out)
