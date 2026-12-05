"""Sync check on an exported clip: frames where the picture jumps brighter (flashes) vs onsets detected in the
clip's own audio track. Timing uses only the video file; timeline.toml + features are used afterwards only to
label each jump (flash, or the picture returning after a silence cut). usage: phase1_sync.py CLIP.mp4 CLIP_START"""
import subprocess
import sys
import numpy as np
import librosa
import scipy.signal as ss
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import params as P

clip, start = sys.argv[1], float(sys.argv[2])
probe = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate',
                        '-of', 'csv=p=0', clip], capture_output=True, text=True, check=True).stdout.strip().split(',')
w, h = int(probe[0]), int(probe[1])
num, den = map(int, probe[2].split('/'))
fps = num / den
sw, sh = w // 8, h // 8
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', clip, '-vf', f'scale={sw}:{sh}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'],
                     capture_output=True, check=True).stdout
L = np.frombuffer(raw, np.uint8).reshape(-1, sh, sw).astype(np.float64).mean((1, 2))
sr = 44100
pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', clip, '-vn', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                     capture_output=True, check=True).stdout
y = np.frombuffer(pcm, np.float32)
print(f'{clip}: {len(L)} frames at {fps:g} fps, audio {len(y) / sr:.3f} s')

d = np.diff(L, prepend=L[0])
thr = 6 * np.median(np.abs(d))
peaks, _ = ss.find_peaks(d, height=thr, distance=int(0.05 * fps))
flash_t = peaks / fps
hop = 64
env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
on = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=hop, units='frames')
on_t = on * hop / sr
prm = P.Params(P.load_settings(P.ROOT / 'viz' / 'timeline.toml'))
print(f'video: {len(flash_t)} brightness jumps above {thr:.2f} grey levels per frame; audio: {len(on_t)} onsets '
      f'(mean spacing {np.diff(on_t).mean() * 1000:.0f} ms)')
print(f'{"frame":>6s} {"shown at s":>10s} {"jump":>6s} {"nearest onset s":>15s} {"offset ms":>9s}  cause (from timeline + features)')
offs = []
for p, t in zip(peaks, flash_t):
    j = np.argmin(np.abs(on_t - t))
    o = (t - on_t[j]) * 1000
    song = start + t
    if np.any(np.abs(prm.flash_t - song) < 0.02):
        cause = 'flash'
        offs.append(o)
    elif np.any(np.abs(prm.silence[:, 1] - song) < 0.02):
        cause = 'picture returns after silence cut'
    else:
        cause = '?'
    print(f'{p:6d} {t:10.4f} {d[p]:6.2f} {on_t[j]:15.4f} {o:9.1f}  {cause}')
offs = np.array(offs)
frame_ms = 1000 / fps
inside = (prm.flash_t >= start) & (prm.flash_t < start + len(L) / fps)
print(f'flashes expected in this clip: {inside.sum()}, detected: {len(offs)}')
print(f'flash offsets (video - audio onset): median {np.median(offs):+.1f} ms, mean |offset| {np.abs(offs).mean():.1f} ms, '
      f'worst {offs[np.argmax(np.abs(offs))]:+.1f} ms; within one frame ({frame_ms:.1f} ms): {np.sum(np.abs(offs) <= frame_ms)}/{len(offs)}')
