"""Vocal stems -> voice.npz (files.voice): the summed voice's level and onset strength at FEAT_RATE, beside features.npz.
params.Voice turns them into the voice pulses and how much the voice leads ([voice] in timeline.toml).

usage: voice.py TIMELINE.toml
"""
import sys
from pathlib import Path
import numpy as np
import soundfile as sf
import librosa

import params as P
from analyze import FEAT_RATE, window_rms

LEVEL_WIN_S = 0.025


def summed_voice(stems, frames, sr):
    voice = np.zeros(frames, np.float64)
    for path, gain in stems.items():
        x, s = sf.read(P.ROOT / path, dtype='float32', always_2d=True)
        if s != sr or len(x) != frames or x.shape[1] != 2:
            raise ValueError(f'{path}: needs {frames} stereo samples at {sr} Hz like the song, has {len(x)} x {x.shape[1]} at {s}')
        voice += gain * (x[:, 0].astype(np.float64) + x[:, 1]) / 2
    return voice


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    s = P.load_settings(Path(sys.argv[1]))
    info = sf.info(s['files']['song'])
    sr, frames = info.samplerate, info.frames
    hop = sr // FEAT_RATE
    n = frames // hop + 1
    if n != len(np.load(P.ROOT / s['files']['features'])['t']):
        raise ValueError('the song does not match features.npz; run analyze.py first')
    voice = summed_voice(s['voice']['stems'], frames, sr)
    level = window_rms(voice, sr, hop, n, LEVEL_WIN_S)
    onset = librosa.onset.onset_strength(y=voice.astype(np.float32), sr=sr, hop_length=hop)[:n].astype(np.float32)
    if len(onset) != n:
        raise RuntimeError(f'onset envelope length {len(onset)} != {n}')
    out = P.ROOT / s['files']['voice']
    np.savez_compressed(out, t=np.arange(n) / FEAT_RATE, level=level, onset=onset, feat_rate=FEAT_RATE, duration=frames / sr)
    print(f'wrote {out} ({out.stat().st_size / 1e6:.1f} MB): {n} samples at {FEAT_RATE} Hz from {len(s["voice"]["stems"])} stems')


if __name__ == '__main__':
    main()
