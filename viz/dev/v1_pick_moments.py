"""For each chosen reference frame, finds the moment in a span of the song whose 9:16 frame is closest in composition
(blurred luminance layout + mean colour). usage: v1_pick_moments.py T0 T1 STEP REF,REF,..."""
import sys
from pathlib import Path
import numpy as np, moderngl
from PIL import Image, ImageFilter
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import params as P, render as R, compare as C
from engine import Engine
t0, t1, step, refs = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), sys.argv[4].split(',')
REF = P.ROOT / 'out' / 'phase2' / 'v1' / 'ref' / 'frames'


def feat(im):
    small = np.asarray(im.convert('RGB').resize((27, 48), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2)), np.float32) / 255
    L = small @ C.LUMA
    return (L - L.mean()) / (L.std() + 1e-6), small.reshape(-1, 3).mean(0)


s = P.load_settings(P.ROOT / 'viz' / 'timeline.toml'); prm = P.Params(s)
ctx = moderngl.create_standalone_context(require=410); W, H = R.frame_size(s, 270); e = Engine(ctx, s, W, H)
ours = []
for t in np.arange(t0, t1, step):
    e.render(prm.frame_for_index(round(t * 60), 60), e.points_for(2.0))
    ours.append((t, feat(Image.fromarray(R.to_u8(R.portrait(e.read(), s))))))
used = []
for r in refs:
    rl, rc = feat(Image.open(REF / f'{r}.jpg'))
    scores = [((ol * rl).mean() - 4 * np.abs(oc - rc).sum(), t) for t, (ol, oc) in ours if all(abs(t - u) > 4 for u in used)]
    sc, t = max(scores)
    used.append(t)
    print(f'{r}: best moment t={t:.2f} s (score {sc:.3f})')
