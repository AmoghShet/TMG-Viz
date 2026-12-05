"""Do flashes land on the same song times at every frame rate? Finds brightness jumps in each clip and matches
them to the look's pulse list. usage: pulse_timing.py CLIP_START CLIP [CLIP ...]"""
import subprocess, sys
from pathlib import Path
import numpy as np
import scipy.signal as ss
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import params as P
import compare as C

start = float(sys.argv[1])
prm = P.Params(P.load_settings(P.ROOT / 'viz' / 'timeline.toml'))
for clip in sys.argv[2:]:
    w, h, fps = C.probe(clip)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', clip, '-vf', 'scale=90:160', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'],
                         capture_output=True, check=True).stdout
    L = np.frombuffer(raw, np.uint8).reshape(-1, 160, 90).astype(float).mean((1, 2))
    d = np.diff(L, prepend=L[0])
    pk, _ = ss.find_peaks(d, height=np.percentile(d, 85), distance=max(1, int(0.08 * fps)))
    shown = start + pk / fps                      # a frame is shown from n/fps; its picture samples (n + 0.5)/fps
    pulses = prm.pulses.t[(prm.pulses.t >= start) & (prm.pulses.t < start + len(L) / fps)]
    off = np.array([shown[np.argmin(np.abs(shown - p))] - p for p in pulses])
    near = np.abs(off) <= 1.0 / fps
    print(f'{Path(clip).name}: {fps:g} fps, {len(pulses)} pulses in the clip, {len(pk)} brightness jumps found; '
          f'pulses with a jump within one frame: {near.sum()}/{len(pulses)}; offset of those (frame start - pulse): '
          f'median {np.median(off[near]) * 1000:+.1f} ms, range {off[near].min() * 1000:+.1f}..{off[near].max() * 1000:+.1f} ms')
