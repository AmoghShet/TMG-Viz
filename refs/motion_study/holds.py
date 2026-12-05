"""Does the picture flow continuously, or hold and then jump? Similarity of each frame's fine structure
to the next frame's, the jumps it finds, and strips of consecutive frames. Usage: python holds.py CLIP LABEL OUTDIR [--audio]"""
import sys, subprocess, numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
sys.argv[0] = 'x'; exec(open(__file__.replace('holds.py', 'motion_study.py')).read().split('def phase_shift')[0])
clip, label, out = sys.argv[1], sys.argv[2], sys.argv[3]
FPS = 30; g = decode(clip, 180, 320, FPS); n = len(g)
det = np.stack([f - gaussian_filter(f, 8) for f in g])
c = np.array([corr(det[i], det[i + 1]) for i in range(n - 1)])
lum = g.mean((1, 2))
print(f'== {label}: {n} frames at {FPS} fps')
print('  frame-to-next similarity of fine structure: median %.3f, 10th pct %.3f, min %.3f' % (np.median(c), np.percentile(c, 10), c.min()))
thr = np.median(c) - 4 * 1.4826 * np.median(np.abs(c - np.median(c)))
jumps = np.where(c < min(thr, 0.9))[0] + 1
print(f'  jump threshold {min(thr,0.9):.3f}: {len(jumps)} jumps in {n/FPS:.1f} s = {len(jumps)/(n/FPS):.1f} per second; share of frames that are jumps {len(jumps)/n*100:.0f}%')
if len(jumps) > 2:
    iv = np.diff(jumps) / FPS
    print('  time between jumps (s): median %.3f; histogram by frames:' % np.median(iv), dict(zip(*np.unique(np.diff(jumps), return_counts=True))))
    hold = c[np.setdiff1d(np.arange(n - 1), np.concatenate([jumps - 1, jumps]))]
    print('  similarity inside holds: median %.3f  | brightness change at a jump: median x%.2f' % (np.median(hold), np.median(lum[jumps] / (lum[jumps - 1] + 1e-9))))
print('  first 90 frames, similarity to next (x100):', ' '.join(f'{int(v*100):d}' for v in c[:90]))
if '--audio' in sys.argv and len(jumps) > 2:
    import librosa
    y, sr = librosa.load(out + f'/{label}_audio.wav', sr=None)
    on = librosa.onset.onset_detect(y=y, sr=sr, hop_length=128, units='time', backtrack=False)
    tj = jumps / FPS; d = np.array([np.min(np.abs(on - t)) for t in tj]); 
    tempo = librosa.feature.tempo(y=y, sr=sr)[0]
    print(f'  audio: {len(on)} onsets, tempo ~{tempo:.0f} BPM (8th note = {30/tempo:.3f} s). Jumps within 50 ms of an onset: {np.mean(d < 0.05)*100:.0f}% (chance level {min(1, len(on)*0.1/(len(y)/sr))*100:.0f}%)')
C = decode(clip, 144, 256, FPS, 'rgb24'); s = 45
strip = np.concatenate([np.concatenate([C[s + r * 12 + i] for i in range(12)], 1) for r in range(2)], 0)
Image.fromarray((np.clip(strip * 1.5, 0, 1) * 255).astype(np.uint8)).save(out + f'/{label}_24_consecutive_frames.png')
