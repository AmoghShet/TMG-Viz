"""Checks the joined full-song files: frame count, duration, audio; every frame of the joined video equals the chunks
in order (no repeat, no gap at the joins); runs of black frames; audio against picture at three hard changes.
usage: verify_full.py OUT_DIR [SUFFIX [CHUNK_NAME=DIR ...]]   (e.g. _v2 05_breakdown_v2=chunks_1080p_v2)"""
import json
import subprocess
import sys
from pathlib import Path
import numpy as np

O = Path(sys.argv[1])
SUFFIX = sys.argv[2] if len(sys.argv) > 2 else ''
CHUNK_DIR = {n: O / 'chunks_1080p' for n in ['01_intro_v4', '02_a_v1', '03_lift_v1', '04_noise_burst_v4', '05_breakdown_v2', '06_climax_v3', '07_outro_v4']}
for kv in sys.argv[3:]:
    k, v = kv.split('=')
    CHUNK_DIR[k] = O / v
names = ['01_intro_v4', '02_a_v1', '03_lift_v1', '04_noise_burst_v4', '05_breakdown_v2', '06_climax_v3', '07_outro_v4']
FPS = 30


def probe(p):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(p)],
                                  capture_output=True, check=True).stdout)
    v = next(s for s in j['streams'] if s['codec_type'] == 'video')
    a = [s for s in j['streams'] if s['codec_type'] == 'audio']
    return v, a, float(j['format']['duration'])


def md5s(p):
    out = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-map', '0:v', '-f', 'framemd5', '-'], capture_output=True,
                         check=True).stdout.decode()
    return [l.split(',')[-1].strip() for l in out.splitlines() if l and not l.startswith('#')]


for o in ('16x9', '9x16'):
    f = O / f'TMG_full_1080p30_{o}{SUFFIX}.mp4'
    v, a, dur = probe(f)
    print(f'== {f.name}: {v["width"]}x{v["height"]} {v["codec_name"]} tag {v.get("codec_tag_string")} {v["r_frame_rate"]} fps, '
          f'{v.get("nb_frames")} frames, duration {dur:.3f} s; audio: {[(s["codec_name"], s["sample_rate"], s.get("duration")) for s in a]}')
    joined = md5s(f)
    chunks, start = [], 0
    for n in names:
        m = md5s(CHUNK_DIR[n] / f'{n}_{o}.mp4')
        chunks += m
        print(f'  chunk {n}: {len(m)} frames, joined frames {start}-{start + len(m) - 1} identical: {joined[start:start + len(m)] == m}')
        start += len(m)
    print(f'  joined {len(joined)} frames = chunks {len(chunks)}; every frame in order: {joined == chunks}')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-vf', 'scale=96:-2:flags=area', '-f', 'rawvideo', '-pix_fmt', 'gray',
                          '-'], capture_output=True, check=True).stdout
    g = np.frombuffer(raw, np.uint8).reshape(len(joined), -1).astype(np.float32).mean(1) / 255
    black = g < 0.012
    runs, i = [], 0
    while i < len(black):
        if black[i]:
            j = i
            while j < len(black) and black[j]:
                j += 1
            runs.append((i / FPS, j / FPS))
            i = j
        else:
            i += 1
    print('  black runs (s): ' + ', '.join(f'{a:.2f}-{b:.2f}' for a, b in runs))
    np.save(O / f'verify_mean_brightness_{o}{SUFFIX}.npy', g)
    if o == '16x9':
        au = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-map', '0:a', '-ac', '1', '-ar', '1000', '-f', 's16le', '-'],
                            capture_output=True, check=True).stdout
        x = np.abs(np.frombuffer(au, np.int16).astype(np.float32)) / 32768
        env = np.convolve(x, np.ones(10) / 10, 'same')
        for t0 in (14.07, 123.16, 244.08):
            seg = env[int((t0 - 0.5) * 1000):int((t0 + 0.5) * 1000)]
            q = np.where(seg < 1e-3)[0]
            at = t0 - 0.5 + q[0] / 1000 if len(q) else float('nan')
            vb = [r for r in runs if abs(r[0] - t0) < 0.5]
            print(f'  hard change near {t0} s: audio goes silent at {at:.3f} s, picture goes black at '
                  f'{vb[0][0] if vb else float("nan"):.3f} s (frame starts every 0.033 s)')
