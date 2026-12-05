# Phase 0 report: setup and audio data

**Written:** 2026-12-04 00:10 IST · **Builder session** · Spec: `PLAN.md` §11 row 0, §7.1.

## Deliverables

| Deliverable | Status | Path |
|---|---|---|
| `.venv` from `/opt/homebrew/bin/python3.13`, all 8 packages, pinned | Met | `.venv/` (449 MB), `viz/requirements.txt` |
| moderngl standalone context + RGBA16F, spike ported, timings | Met | `viz/dev/gl_spike_moderngl.py`, `out/phase0/gl_spike_moderngl.png` |
| `viz/analyze.py` → `viz/features.npz` (all §7.1 features except beats, unsmoothed) | Met | `viz/analyze.py`, `viz/features.npz` (3.4 MB) |
| Overview plot: features over spectrogram, silences and sections marked | Met | `out/phase0/features_overview.png` (4000×2600), plus 62 s zooms `features_zoom_{1..4}.png` |
| Comparison with `TMG_analysis.md` | Met, mismatches below | `out/phase0/checks.txt` |
| Tempo evidence (120 vs ~132) | Met, evidence only | `out/phase0/checks.txt` |

## Commands

```bash
cd "/Users/amoghshet/Documents/TMG Viz"
/opt/homebrew/bin/python3.13 -m venv .venv
.venv/bin/pip install numpy librosa soundfile moderngl glfw sounddevice pillow matplotlib
.venv/bin/pip freeze > viz/requirements.txt
.venv/bin/python viz/dev/gl_spike_moderngl.py out/phase0/gl_spike_moderngl.png
SONG="/Users/amoghshet/Library/Mobile Documents/com~apple~CloudDocs/Music/Mo/Dysthymic [LP]/6. Today's Modern Graves.wav"
.venv/bin/python viz/analyze.py "$SONG" viz/features.npz out/phase0/features_overview.png
.venv/bin/python viz/dev/phase0_checks.py "$SONG" viz/features.npz out/phase0 > out/phase0/checks.txt
```

pip reached the network from this session; no sandbox exception was needed. Install from the pin: `.venv/bin/pip install -r viz/requirements.txt`.

## 1. Environment

Python 3.13 (Homebrew). Key pins: numpy 2.5.5, librosa 1.0.1, soundfile 0.14.0, scipy 1.18.1, moderngl 5.13.0 (glcontext 3.2.0), glfw 2.11.0, sounddevice 0.5.6, pillow 13.0.0, matplotlib 3.11.2. All import. scipy imports cleanly here (the pyenv 3.10 dyld crash doesn't apply).

## 2. moderngl GPU check

`moderngl.create_standalone_context(require=410)` → `GL 4.1 Metal - 91.7 | Apple A18 Pro`. RGBA16F texture + framebuffer works; float readback max 43.7, so values above 1.0 are kept. Same shader as `gl_spike.py`, 8 flow steps. Both scripts were run back to back in this session:

| Size, points | moderngl (median of 5) | ctypes original, today | Original figure in PLAN.md |
|---|---|---|---|
| 1280×720, 1M | 12 ms | 12 ms | n/a |
| 1280×720, 4M | 51 ms | 52 ms | n/a |
| 1280×720, 8M | 104 ms | 104 ms | n/a |
| 3840×2160, 1M | 14 ms | 14 ms | 13 ms (§5.1) |
| 3840×2160, 4M | 59 ms | 59 ms | **63 ms** |
| 3840×2160, 8M | 120 ms | 124 ms | 124 ms |
| 4K 8-bit readback | 3–20 ms | 3–4 ms | 3–34 ms |

The moderngl frame at uT=0.3, 8M points, 1280×720 is **pixel-identical** to the ctypes spike's `spike.png` (mean abs diff 0.0). moderngl adds no measurable overhead.

## 3. `viz/analyze.py` and `features.npz`

**Feature rate: 300 Hz (hop 147 samples at 44.1 kHz).** Why:
- 147 samples is an exact integer hop at the song's own rate, so there's no resampling and no rounding drift over 248 s.
- 300 / 60 = 5, so every 60 fps frame time falls exactly on a sample. Sub-frames between samples are linearly interpolated.
- Spacing is 3.3 ms, well under the shortest analysis window (10 ms) and far under the 200–300 ms lag the mapping will add. So each series is oversampled and linear interpolation adds no visible error.
- Cost is small: 74,401 samples per series, 3.4 MB compressed in total.

The script fails fast if the input isn't stereo or its rate isn't a multiple of 300. Each value is centred on its timestamp: windows are centred and filters are zero-phase (`sosfiltfilt`), so no feature adds its own lag.

| Key | Definition | Window |
|---|---|---|
| `t` | sample times, `k/300` s | n/a |
| `level` | mono (L+R)/2 RMS, linear | 50 ms |
| `sub` `bass` `mid` `high` `air` | RMS of 4th-order Butterworth bands 20–60 / 60–250 / 250–2k / 2k–6k / 6k–20k Hz | 50 / 25 / 10 / 10 / 10 ms |
| `pump` | (<150 Hz RMS over 25 ms) ÷ (its RMS over 1 s): pulse depth, independent of section loudness | 25 ms / 1 s |
| `onset`, `hits_t`, `hits_s` | librosa onset strength at hop 147, plus peak-picked hit times and strengths (992 hits) | 46 ms STFT |
| `brightness` | spectral centroid, Hz (chunked STFT, 8192 frames per chunk) | 46 ms |
| `noisiness` | spectral flatness | 46 ms |
| `width` | side energy ÷ mid energy (same definition as `TMG_analysis.md`) | 50 ms |
| `silence` | [start, end] intervals where 10 ms RMS < −50 dBFS for ≥ 50 ms | 10 ms |
| `chord_novelty`, `chord_t`, `chord_s`, `chord_root` | bass chroma (CQT C1–B3 folded to 12 classes); novelty = cosine distance of the mean chroma 1 s before vs 1 s after; peaks ≥ 0.15, at least 2 s apart; root = strongest class in the next 1 s (0 = C) | 1 s context |
| `section_curve_t`, `section_novelty`, `section_t`, `section_p` | Foote checkerboard novelty on a MFCC + chroma self-similarity matrix (0.5 s hop, 8 s kernel); boundaries = peaks with prominence ≥ 0.1; `section_p` = prominence | 8 s kernel |
| `feat_rate`, `duration` | 300, 248.0 | n/a |

Nothing is smoothed beyond the analysis windows. Edge cases are written as 0 where a feature is undefined over **digital** silence (below −100 dBFS): pump, brightness, noisiness and width. Without this, flatness would read 1.0, the maximum, on silence.

Run time is 78 s wall clock with peak RSS 1.78 GB. Most of that is librosa's whole-song onset STFT and the CQT; I didn't chunk those. That's acceptable for a one-off offline step, but it's the figure to watch on 8 GB.

`section_t` is stored as detected data only. Section-to-look placement belongs to `timeline.toml` (Phase 5), and nothing reads `section_t` automatically.

## 4. Comparison with `TMG_analysis.md`

Full numbers are in `out/phase0/checks.txt`. Mismatches are reported here; I tuned nothing to remove them.

**Dropouts (−50 dBFS, ≥ 50 ms):**

| Doc says | Detected | Verdict |
|---|---|---|
| ~0:14 | 0:14.1–0:14.6 (523 ms, floor −79 dBFS) | Match |
| ~0:24 | Only a 57 ms dip at 0:24.5 (floor −54 dBFS). It belongs to a series of ~100 ms dips at 0:22.7 / 0:24.5 / 0:26.3, spaced 1.82 s (= 4 beats at 132 BPM). | **Mismatch.** The second real dropout is at **0:28.1 (170 ms) + 0:28.6–0:29.1 (573 ms)**, which the doc doesn't list. The doc's 8 s windows probably blurred this. |
| 1:55–2:04 gaps | 1:59.5, 2:01.1, 2:01.3, 2:03.2, each 57–97 ms; in the −40 dB list, pairs every ~1.8 s | Partial match. They are short gate-like gaps, not long dropouts. None between 1:55 and 1:59. |
| silence from ~4:05 | below −50 dBFS from 4:04.1; digital silence from about 4:05.2 | Match |

The silence threshold changes the list a lot (26 intervals at −40, 14 at −50, 8 at −60, 3 at −70; table in `checks.txt`). −50 dBFS and 50 ms are my analysis defaults, not values the plan fixes. They decide where the picture cuts to black, so they are an open question below. Also: during the 0:14 dropout the residual floor (−79 dBFS) is above the digital-silence gate, so brightness reads about 10 kHz and noisiness about 0.2 there. The mapping stage has to gate these by `level` or `silence`.

**Section boundaries:** the detector finds a boundary at almost every 4-bar phrase (median spacing 7.5 s; 16 beats at 132 BPM = 7.27 s). Ranked by prominence, the five strongest are **2:07.5 (0.95), 2:47.5 (0.65), 1:27.5 (0.58), 2:18.5 (0.44), 3:31.5 (0.43)**.

| Doc | Nearest detected | Note |
|---|---|---|
| 0:14.6 | none | **Missed.** The 0:14 dropout is not a timbre change at the 8 s kernel scale. |
| 0:44.2 | 0:44.0 (prominence 0.26) | Found, but weaker than several phrase boundaries inside section A |
| 1:27 | 1:27.5 (0.58) | Match |
| 2:08.1 | 2:07.5 (0.95) | Match, strongest in the song |
| 2:40.9 | 2:40.5 (0.19) | Weak |
| 2:47.7 | 2:47.5 (0.65) | Match |
| 3:24.6 | 3:24.5 (0.25) | Weak |
| 3:31.5 | 3:31.5 (0.43) | Match |

The novelty curve also starts high at 0:00, an edge effect of zero padding; 0:00 isn't counted as a boundary. In the plot, line thickness follows prominence.

**Chord steps:**
- **Breakdown (2:07–2:47): clean.** Detected D♯ 2:07.6 → C♯ 2:11.1 → A♯ 2:14.7 → F 2:18.3, then the same loop again, 12 changes in all with strengths 0.43–0.82. Spacing: median 3.622 s, overall fit 3.616 s per step. That is **not 4 s**: it's 8 beats at 132.7 BPM (8 beats at 120 would be 4.000 s). The loop order is D♯ C♯ A♯ F, the doc's F → E♭ → D♭ → B♭ rotated to start on E♭. Same chords; the starting point depends on where 2:07 falls.
- **Climax (2:47–3:31): partial.** 9 changes after 2:47.4 (2:51.4, 2:58.4, 3:02.1, 3:05.9, 3:09.3, 3:12.9, 3:16.4, 3:24.1, 3:31.1). All sit near the 3.62 s grid, but steps at about 2:54.7, 3:20.0 and 3:27.3 are missing, and the roots don't follow the clean D♯ C♯ A♯ F order (G and F appear). With drums back, bass chroma is a weaker detector here. **Mismatch** with the doc's "the progression continues".
- **Not in the doc:** the same D♯ → C♯ → A♯ → F steps also show in section A (1:02–1:13) and the lift (1:31–1:56).

**Other checks:**
- **Filter sweep:** the breakdown centroid in the doc's own 8 s windows is 246 / 558 / 807 / 1134 / 1351 Hz, against the doc's 224 / 551 / 809 / 1124 / 1298. Match.
- **Width:** the energy-weighted side/mid in the doc's 8 s windows matches the doc's column to 2 decimals in all 11 windows checked. The unsmoothed 50 ms `width`, though, spikes above 1 in the intro's pump troughs, where mid energy is tiny. The mapping stage should weight width by energy (or smooth it) rather than use it raw.
- **Riser:** the noise burst is at **2:04–2:08** (noisiness median 0.026, air −21 dBFS, centroid 5.2 kHz). Before that, brightness already rises to about 3.6 kHz from 1:56. This fits the doc's 1:59 window (8 s windows starting at 1:59.7).

## 5. Tempo evidence (no tempo chosen)

| Test | 120 BPM | ~132 BPM |
|---|---|---|
| Phase coherence of all 992 hits on a fixed grid, whole track (0 = unrelated, 1 = all on the beat) | R = 0.022 | Peak at **132.01 BPM**, R = 0.253. The next peak (132.66) is 0.095. |
| Same, per 16 s window with a free phase (favours any tempo) | R 0.01–0.13 | Best local tempo 131.4–133.3 in every window that has enough hits; R 0.16–0.41 |
| Grid phase at 132.01 BPM across windows | n/a | Varies between 4° and 62° with no trend, so one fixed grid holds across the whole song: steady tempo, no drift |
| Median distance of hits from one fixed grid (uniform random = P/4) | 122 ms (random: 125) | 93 ms (random: 114) |
| Onset autocorrelation at 4 / 8 / 16 beats | −0.005 / −0.049 / −0.028 (at 2.0 / 4.0 / 8.0 s) | 0.751 / 0.745 / 0.677 (at 1.818 / 3.636 / 7.272 s). The strongest lag in each range gives 131.87 / 131.99 / 131.99 BPM. |
| Breakdown chord period | would be 4.000 s | measured 3.616–3.622 s, i.e. 132.5–132.7 BPM |
| Dip spacing in the intro and at 2:00 | n/a | 1.82 s = 4 beats at 132 |

The audio carries no trace of a 120 BPM grid. Every test lands on **132.0 BPM (±0.1)**, steady for the whole track. The "Tempo: 120.0" marker doesn't describe the audio. I also checked 130.6 BPM (120 × 48/44.1, the figure a sample-rate mismatch would give): R = 0.019, so that explanation is ruled out. Whether to lock anything to a grid is still the user's call (§13 #6).

## 6. Not verified

- Nobody has heard the song against the plot. The user should check the 0:28.1–0:29.1 dropout and the 2:04–2:08 noise burst by ear.
- Live window and audio playback (glfw, sounddevice) were only import-tested. They get exercised in Phase 1.
- `chord_root` is the bass's strongest pitch class, not a chord label.

## 7. Deviations from PLAN.md

- **§7.1 "silence: about 0:14, 0:24, 1:55–2:04":** detected at 0:14.1, **0:28.1–0:29.1**, and short gaps at 1:59.5–2:03.3. Only a 57 ms dip at 0:24.5. Reported, not changed.
- **§7.1 / §8 "4-second chord steps":** measured 3.62 s (8 beats at 132 BPM).
- **§8 "riser at about 2:00":** the noise burst itself is at 2:04–2:08.
- Added to the npz beyond §7.1: the `onset` envelope (needed for `hits`), `chord_novelty`, and the section novelty, boundaries and prominences (data only).

None of these change the plan's design. They change timestamps that §8 and `timeline.toml` will use.

## 8. Open questions

1. **Silence threshold and minimum length** (`SILENCE_DB = -50`, `SILENCE_MIN_S = 0.05` in `analyze.py`). They decide which gaps cut to black. At −50: 0:14.1, 0:28.1, 0:28.6, plus short gaps at 0:22.7, 0:24.5, 1:59.5–2:03.2 and the end. At −60 only 0:14 and 0:28 remain. Should the threshold move to `timeline.toml` (Phase 1), so the choice is the user's?
2. **Band edges** (20/60/250/2k/6k/20k Hz) and the other window constants are analysis constants in `analyze.py`, not art settings. Keep them there?
3. **Section boundaries:** the detector reports phrases (every ~7.3 s), not sections. For Phase 5 the user's ear and `TMG_analysis.md` should place sections, with `section_t` / `section_p` as reference only.
