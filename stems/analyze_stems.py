"""Each stem of Today's Modern Graves, measured over the whole song: level, where it plays, its spectrum, stereo
placement and note onsets, and how the stems add up to the instrumental and the master. Writes stems/features.npz.
Usage: python stems/analyze_stems.py"""
import tomllib
from pathlib import Path
import numpy as np
import soundfile as sf
import librosa
from scipy.signal import butter, sosfiltfilt

ROOT = Path(__file__).resolve().parents[1]
AUDIO = ROOT / 'stems' / 'audio'
STEMS = {'drums': 'only drums.wav', 'percussion': 'only percussion (near the centre).wav', 'bass': 'only bass.wav',
         'synth': 'Only synth.wav', 'sfx': 'only SFX.wav', 'vocal1': 'vocal track 1.wav', 'vocal2': 'vocal track 2.wav',
         'vocal3': 'vocal track 3.wav', 'vocal4': 'vocal track 4.wav', 'vocal5': 'vocal track 5.wav',
         'instrumental': 'only instrumental.wav'}
# the user's own parts of the song (whiteboard, 2026-12-04), each start on the nearest detected hit
PARTS = [('build 1', 0.0), ('build 2', 15.03), ('build 3', 29.14), ('calm vocals', 44.02), ('bridge', 71.89),
         ('chorus', 87.89), ('intro-like build', 115.99), ('vibe switch', 123.79), ('vocals come in', 138.33),
         ('slow build a', 167.43), ('slow build b', 183.26), ('outro', 211.06)]
BANDS = [('sub', 20, 60), ('bass', 60, 250), ('low-mid', 250, 2000), ('high', 2000, 8000), ('air', 8000, 20000)]
RATE = 20                     # envelope values per second
db = lambda x: 20 * np.log10(np.maximum(x, 1e-9))


def envelope(x, sr):
    n = sr // RATE
    m = len(x) // n
    return np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(1))


def analyse(name, path):
    x, sr = sf.read(path, dtype='float32', always_2d=True)
    L, R = x[:, 0], x[:, 1]
    mid, side = (L + R) / 2, (L - R) / 2
    out = {'sr': sr, 'peak_db': db(np.abs(x).max()), 'rms_db': db(np.sqrt((mid ** 2).mean())),
           'env': envelope(mid, sr), 'env_L': envelope(L, sr), 'env_R': envelope(R, sr), 'env_side': envelope(side, sr)}
    for b, lo, hi in BANDS:
        sos = butter(4, [lo, min(hi, sr / 2 - 100)], btype='band', fs=sr, output='sos')
        out['band_' + b] = envelope(sosfiltfilt(sos, mid).astype(np.float32), sr)
    y = librosa.resample(mid, orig_sr=sr, target_sr=22050)
    hop = 256
    o = librosa.onset.onset_strength(y=y, sr=22050, hop_length=hop)
    out['onset_env'] = o.astype(np.float32)
    out['onset_rate'] = 22050 / hop
    out['onsets_t'] = librosa.onset.onset_detect(onset_envelope=o, sr=22050, hop_length=hop, units='time', backtrack=False)
    S = np.abs(librosa.stft(y, n_fft=2048, hop_length=1024)) ** 2
    f = librosa.fft_frequencies(sr=22050, n_fft=2048)
    out['centroid'] = ((S * f[:, None]).sum(0) / (S.sum(0) + 1e-12)).astype(np.float32)
    out['centroid_rate'] = 22050 / 1024
    return out, mid


def main():
    res, mids = {}, {}
    for name, fn in STEMS.items():
        res[name], mids[name] = analyse(name, AUDIO / fn)
        print('analysed', name, flush=True)
    settings = tomllib.loads((ROOT / 'viz' / 'timeline.toml').read_text())
    master, sr = sf.read(settings['files']['song'], dtype='float32', always_2d=True)
    master = master.mean(1)
    parts_sum = sum(mids[k] for k in ('drums', 'percussion', 'bass', 'synth', 'sfx'))
    vocals = sum(mids[k] for k in ('vocal1', 'vocal2', 'vocal3', 'vocal4', 'vocal5'))
    n = min(len(master), len(parts_sum))
    resid = lambda a, b: db(np.sqrt(((a[:n] - b[:n]) ** 2).mean())) - db(np.sqrt((b[:n] ** 2).mean()))
    print(f'five instrument stems against "only instrumental": difference {resid(parts_sum, mids["instrumental"]):+.1f} dB relative to it')
    print(f'instrumental + five vocals against the master: difference {resid(mids["instrumental"] + vocals, master):+.1f} dB relative to it')
    g = np.dot(mids['instrumental'][:n] + vocals[:n], master[:n]) / np.dot(master[:n], master[:n])
    print(f'  best-fit gain of stems sum to master {db(abs(g)):+.1f} dB; master rms {db(np.sqrt((master ** 2).mean())):.1f} dBFS, stems sum rms {db(np.sqrt(((mids["instrumental"] + vocals) ** 2).mean())):.1f} dBFS')
    flat = {f'{k}/{kk}': v for k, d in res.items() for kk, v in d.items()}
    flat['parts_name'] = np.array([p for p, _ in PARTS]); flat['parts_start'] = np.array([s for _, s in PARTS])
    flat['env_master'] = envelope(master, sr)
    np.savez_compressed(ROOT / 'stems' / 'features.npz', **flat)
    print('wrote stems/features.npz')


if __name__ == '__main__':
    main()
