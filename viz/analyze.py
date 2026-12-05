"""Song -> features.npz (unsmoothed, sampled at FEAT_RATE) + an overview plot.

usage: analyze.py SONG.wav OUT_features.npz OUT_overview.png TIMELINE.toml
(the timeline only supplies the silence threshold used to shade the plot)
"""
import sys
from pathlib import Path
import numpy as np
import soundfile as sf
import librosa
import scipy.signal as ss

import params as P

FEAT_RATE = 300
BANDS = {'sub': (20, 60), 'bass': (60, 250), 'mid': (250, 2000), 'high': (2000, 6000), 'air': (6000, 20000)}
BAND_WIN_S = {'sub': 0.050, 'bass': 0.025, 'mid': 0.010, 'high': 0.010, 'air': 0.010}
LEVEL_WIN_S = 0.050
WIDTH_WIN_S = 0.050
PUMP_LOWPASS_HZ = 150
PUMP_WIN_S = 0.025
PUMP_NORM_S = 1.0
STFT_N = 2048
LEVEL_FAST_WIN_S = 0.010
CHORD_HOP = 1024
CHORD_CTX_S = 1.0
CHORD_MIN_GAP_S = 2.0
CHORD_MIN_NOVELTY = 0.15
SECTION_HOP_S = 0.5
SECTION_KERNEL_S = 8.0
SECTION_MIN_GAP_S = 6.0
SECTION_PEAK_PROMINENCE = 0.1
DIGITAL_SILENCE = 1e-5
# boundaries listed in TMG_analysis.md (segmentation list + the 1:27 section start), drawn for comparison only
DOC_BOUNDARIES_S = [14.6, 44.2, 87.0, 128.1, 160.9, 167.7, 204.6, 211.5]
PITCH = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']


def load(path):
    x, sr = sf.read(path, dtype='float32', always_2d=True)
    if x.shape[1] != 2:
        raise ValueError(f'expected stereo, got {x.shape[1]} channels')
    if sr % FEAT_RATE:
        raise ValueError(f'sample rate {sr} is not a multiple of FEAT_RATE {FEAT_RATE}')
    return x, sr


def window_rms(sig, sr, hop, n, win_s):
    w = int(round(win_s * sr))
    c = np.concatenate([[0.0], np.cumsum(sig.astype(np.float64) ** 2)])
    centres = np.arange(n) * hop
    a = np.clip(centres - w // 2, 0, len(sig))
    b = np.clip(centres + w - w // 2, 0, len(sig))
    return np.sqrt((c[b] - c[a]) / w).astype(np.float32)


def bandpass(sig, sr, lo, hi):
    sos = ss.butter(4, [lo, hi], btype='bandpass', fs=sr, output='sos')
    return ss.sosfiltfilt(sos, sig)


def lowpass(sig, sr, hz):
    return ss.sosfiltfilt(ss.butter(4, hz, btype='lowpass', fs=sr, output='sos'), sig)


def moving_mean(v, w):
    c = np.concatenate([[0.0], np.cumsum(v.astype(np.float64))])
    i = np.arange(len(v))
    a = np.clip(i - w // 2, 0, len(v))
    b = np.clip(i + w - w // 2, 0, len(v))
    return c[b] - c[a], b - a


def spectral(mono, sr, hop, n):
    pad = np.pad(mono, STFT_N // 2)
    cen = np.empty(n, np.float32)
    flat = np.empty(n, np.float32)
    chunk = 8192
    for i0 in range(0, n, chunk):
        i1 = min(n, i0 + chunk)
        seg = pad[i0 * hop:(i1 - 1) * hop + STFT_N]
        S = np.abs(librosa.stft(seg, n_fft=STFT_N, hop_length=hop, center=False))
        cen[i0:i1] = librosa.feature.spectral_centroid(S=S, sr=sr)[0]
        flat[i0:i1] = librosa.feature.spectral_flatness(S=S)[0]
    return cen, flat


def chords(mono, sr, t_feat):
    C = np.abs(librosa.cqt(mono, sr=sr, hop_length=CHORD_HOP, fmin=librosa.note_to_hz('C1'), n_bins=36))
    chroma = C.reshape(3, 12, -1).sum(0)
    chroma /= np.linalg.norm(chroma, axis=0, keepdims=True) + 1e-9
    rate = sr / CHORD_HOP
    k = int(round(CHORD_CTX_S * rate))
    nf = chroma.shape[1]
    nov = np.zeros(nf, np.float32)
    root = np.zeros(nf, np.int64)
    for i in range(k, nf - k):
        a = chroma[:, i - k:i].mean(1)
        b = chroma[:, i:i + k].mean(1)
        nov[i] = 1 - a @ b / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9)
        root[i] = int(np.argmax(b))
    peaks, _ = ss.find_peaks(nov, height=CHORD_MIN_NOVELTY, distance=int(CHORD_MIN_GAP_S * rate))
    t_chroma = np.arange(nf) / rate
    return (np.interp(t_feat, t_chroma, nov).astype(np.float32),
            peaks / rate, nov[peaks], root[peaks])


def sections(mono, sr):
    hop = int(SECTION_HOP_S * sr)
    mf = librosa.feature.mfcc(y=mono, sr=sr, n_mfcc=20, hop_length=hop, n_fft=8192)
    ch = librosa.feature.chroma_stft(y=mono, sr=sr, hop_length=hop, n_fft=8192)
    X = np.vstack([librosa.util.normalize(mf, axis=1), librosa.util.normalize(ch, axis=1)])
    X /= np.linalg.norm(X, axis=0, keepdims=True) + 1e-9
    R = X.T @ X
    L = int(SECTION_KERNEL_S / SECTION_HOP_S)
    g = np.outer(*(2 * [ss.windows.gaussian(2 * L, L / 2)]))
    sign = np.ones((2 * L, 2 * L)); sign[:L, L:] = -1; sign[L:, :L] = -1
    K = g * sign
    Rp = np.pad(R, L, mode='constant')
    nov = np.array([(Rp[i:i + 2 * L, i:i + 2 * L] * K).sum() for i in range(R.shape[0])])
    nov = np.maximum(nov, 0) / nov.max()
    peaks, props = ss.find_peaks(nov, prominence=SECTION_PEAK_PROMINENCE, distance=int(SECTION_MIN_GAP_S / SECTION_HOP_S))
    return (np.arange(len(nov)) * SECTION_HOP_S, nov.astype(np.float32), peaks * SECTION_HOP_S,
            props['prominences'].astype(np.float32))


def analyze(path):
    x, sr = load(path)
    hop = sr // FEAT_RATE
    n = len(x) // hop + 1
    t = np.arange(n) / FEAT_RATE
    L, R = x[:, 0].astype(np.float64), x[:, 1].astype(np.float64)
    mid, side = (L + R) / 2, (L - R) / 2
    f = {'t': t.astype(np.float64)}
    f['level'] = window_rms(mid, sr, hop, n, LEVEL_WIN_S)
    for name, (lo, hi) in BANDS.items():
        f[name] = window_rms(bandpass(mid, sr, lo, hi), sr, hop, n, BAND_WIN_S[name])
    low = window_rms(lowpass(mid, sr, PUMP_LOWPASS_HZ), sr, hop, n, PUMP_WIN_S)
    s, cnt = moving_mean(low.astype(np.float64) ** 2, int(PUMP_NORM_S * FEAT_RATE))
    norm = np.sqrt(s / cnt)
    # pump is undefined over digital silence; 0 there
    f['pump'] = np.where(norm > DIGITAL_SILENCE, low / np.maximum(norm, DIGITAL_SILENCE), 0).astype(np.float32)
    mono32 = mid.astype(np.float32)
    f['onset'] = librosa.onset.onset_strength(y=mono32, sr=sr, hop_length=hop)[:n].astype(np.float32)
    if len(f['onset']) != n:
        raise RuntimeError(f'onset envelope length {len(f["onset"])} != {n}')
    hit_frames = librosa.onset.onset_detect(onset_envelope=f['onset'], sr=sr, hop_length=hop)
    f['hits_t'] = hit_frames / FEAT_RATE
    f['hits_s'] = f['onset'][hit_frames]
    cen, flat = spectral(mono32, sr, hop, n)
    live = f['level'] > DIGITAL_SILENCE
    # centroid and flatness are undefined over digital silence (flatness would read 1.0); 0 there
    f['brightness'] = np.where(live, cen, 0).astype(np.float32)
    f['noisiness'] = np.where(live, flat, 0).astype(np.float32)
    me = window_rms(mid, sr, hop, n, WIDTH_WIN_S) ** 2
    se = window_rms(side, sr, hop, n, WIDTH_WIN_S) ** 2
    f['width'] = np.where(me > DIGITAL_SILENCE ** 2, se / np.maximum(me, DIGITAL_SILENCE ** 2), 0).astype(np.float32)
    f['level_fast'] = window_rms(mid, sr, hop, n, LEVEL_FAST_WIN_S)
    f['chord_novelty'], f['chord_t'], f['chord_s'], f['chord_root'] = chords(mono32, sr, t)
    f['section_curve_t'], f['section_novelty'], f['section_t'], f['section_p'] = sections(mono32, sr)
    f['feat_rate'] = np.int64(FEAT_RATE)
    f['duration'] = np.float64(len(x) / sr)
    return f, mono32, sr


def mmss(v, _=None):
    return f'{int(v // 60)}:{int(v % 60):02d}'


def plot(f, mono, sr, out, xlim=None, width_in=40):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MultipleLocator, FuncFormatter
    db = lambda v: 20 * np.log10(np.maximum(v, 1e-6))
    t = f['t']
    S = librosa.amplitude_to_db(np.abs(librosa.stft(mono, n_fft=4096, hop_length=2048)), ref=np.max)
    ts = np.arange(S.shape[1]) * 2048 / sr
    fr = librosa.fft_frequencies(sr=sr, n_fft=4096)
    fig, ax = plt.subplots(7, 1, figsize=(width_in, 26), sharex=True,
                           gridspec_kw={'height_ratios': [4, 2.2, 1, 1.4, 1, 1, 1.4]})
    ax[0].pcolormesh(ts, fr[1:], S[1:], cmap='magma', vmin=-80, vmax=0, shading='auto', rasterized=True)
    ax[0].set_yscale('log'); ax[0].set_ylim(20, 20000); ax[0].set_ylabel('Hz')
    ax[0].plot(t, np.maximum(f['brightness'], 20), color='cyan', lw=0.6, label='brightness (centroid)')
    ax[0].legend(loc='upper right', fontsize=11)
    ax[0].set_title("Today's Modern Graves: features (unsmoothed, 300 Hz). Red shading = silence at the timeline.toml threshold. "
                    "White/black solid = detected section boundary, thicker = more prominent. Yellow dashed = boundary listed in TMG_analysis.md", fontsize=14)
    ax[1].plot(t, db(f['level']), color='k', lw=0.6, label='level')
    for name, c in zip(BANDS, ['#5b2a86', '#1f77b4', '#2ca02c', '#ff7f0e', '#d62728']):
        ax[1].plot(t, db(f[name]), color=c, lw=0.4, alpha=0.8, label=f'{name} {BANDS[name][0]}-{BANDS[name][1]} Hz')
    ax[1].set_ylim(-80, 0); ax[1].set_ylabel('dBFS'); ax[1].legend(loc='lower left', ncol=6, fontsize=10)
    ax[2].plot(t, f['pump'], color='#5b2a86', lw=0.4); ax[2].set_ylabel('pump\n(low/1 s RMS)')
    ax[3].plot(t, f['onset'], color='0.5', lw=0.3)
    ax[3].plot(f['hits_t'], f['hits_s'], 'v', color='#d62728', ms=3); ax[3].set_ylabel('onset env\n▼ hits')
    ax[4].semilogy(t, np.maximum(f['noisiness'], 1e-5), color='#8c564b', lw=0.4); ax[4].set_ylabel('noisiness\n(flatness)')
    ax[5].plot(t, f['width'], color='#17becf', lw=0.4); ax[5].set_ylabel('width\n(side/mid energy)')
    ax[5].set_ylim(0, max(0.6, np.percentile(f['width'], 99.5)))
    ax[6].plot(t, f['chord_novelty'], color='#2ca02c', lw=0.6); ax[6].set_ylabel('chord change\n(bass chroma)')
    for ct, cs, cr in zip(f['chord_t'], f['chord_s'], f['chord_root']):
        ax[6].annotate(PITCH[cr], (ct, cs), fontsize=9, ha='center', va='bottom')
    ax[6].plot(f['chord_t'], f['chord_s'], 'o', color='#2ca02c', ms=3)
    ax[6].plot(f['section_curve_t'], f['section_novelty'], color='0.6', lw=0.8, ls=':', label='section novelty')
    ax[6].legend(loc='upper left', fontsize=10)
    doc = DOC_BOUNDARIES_S
    for a in ax:
        for s0, s1 in f['silence']:
            a.axvspan(s0, s1, color='red', alpha=0.35, lw=0)
        for b, pr in zip(f['section_t'], f['section_p']):
            a.axvline(b, color='w' if a is ax[0] else 'k', lw=0.4 + 4 * pr)
        for b in doc:
            a.axvline(b, color='gold', lw=1.0, ls='--')
    ax[-1].xaxis.set_major_locator(MultipleLocator(5 if xlim is None else 1))
    ax[-1].xaxis.set_minor_locator(MultipleLocator(1 if xlim is None else 0.25))
    ax[-1].xaxis.set_major_formatter(FuncFormatter(mmss if xlim is None else (lambda v, _: f'{int(v // 60)}:{v % 60:04.1f}')))
    ax[-1].set_xlim(xlim or (0, f['duration']))
    for a in ax:
        a.grid(axis='x', which='major', alpha=0.3)
        a.tick_params(labelbottom=True, labelsize=10)
    plt.tight_layout()
    plt.savefig(out, dpi=100)
    plt.close(fig)


def main():
    if len(sys.argv) != 5:
        raise SystemExit(__doc__)
    song, out_npz, out_png, timeline = map(Path, sys.argv[1:])
    if not song.is_file():
        raise FileNotFoundError(song)
    sil = P.load_settings(timeline)['silence']
    f, mono, sr = analyze(song)
    np.savez_compressed(out_npz, **f)
    f['silence'] = P.silence_intervals(f['level_fast'], FEAT_RATE, sil['threshold_db'], sil['min_length'])
    plot(f, mono, sr, out_png)
    print(f'wrote {out_npz} ({out_npz.stat().st_size / 1e6:.1f} MB), {out_png}')
    print(f'{len(f["t"])} samples at {FEAT_RATE} Hz, {len(f["hits_t"])} hits, '
          f'{len(f["silence"])} silences at {sil["threshold_db"]} dBFS / {sil["min_length"]} s (plot only), '
          f'{len(f["chord_t"])} chord changes, {len(f["section_t"])} section boundaries')


if __name__ == '__main__':
    main()
