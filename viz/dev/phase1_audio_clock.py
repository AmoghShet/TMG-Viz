"""Checks live.py's audio clock with the song's samples replaced by silence (nothing audible plays).
Prints how the song time from the stream tracks wall time while playing, after a seek, and while paused."""
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import live
import params as P

s = P.load_settings(live.SETTINGS)
a = live.Audio(s['files']['song'])
a.data = np.zeros_like(a.data)
print(f'stream latency {a.stream.latency * 1000:.1f} ms, blocksize {a.stream.blocksize}, sr {a.sr}')


def sample(seconds):
    w, t = [], []
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        w.append(time.monotonic()); t.append(a.now())
        time.sleep(0.004)
    return np.array(w), np.array(t)


a.seek(60.0); a.toggle()
w, t = sample(3.0)
k = len(w) // 10
slope, icpt = np.polyfit(w[k:], t[k:], 1)
res = t[k:] - (slope * w[k:] + icpt)
print(f'playing from 60.0: {len(t)} samples, song-time/wall-time slope {slope:.5f}, '
      f'residual jitter rms {res.std() * 1000:.2f} ms, max {np.abs(res).max() * 1000:.2f} ms, '
      f'backward steps {int((np.diff(t) < 0).sum())}')
a.seek(120.0)
w, t = sample(1.0)
print(f'after seek to 120.0: first {t[0]:.3f}, after 1 s {t[-1]:.3f}')
a.toggle()
p0 = a.now(); time.sleep(0.5); p1 = a.now()
print(f'paused: {p0:.4f} -> {p1:.4f} after 0.5 s')
a.close()
