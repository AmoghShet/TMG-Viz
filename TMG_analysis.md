# "Today's Modern Graves": Track Analysis

**Artist:** Mo · **Album:** *Dysthymic* [LP], track 6 · **Composer:** Amogh Shet · **Year:** 2026
**Source file:** `~/Library/Mobile Documents/com~apple~CloudDocs/Music/Mo/Dysthymic [LP]/6. Today's Modern Graves.wav`
**Analysed:** 2026-12-03, by signal analysis (ffmpeg EBU R128, librosa 0.11 / 1.0.1). Nobody listened to the track. Read the harmonic and arrangement notes as measurements plus interpretation. They are not a transcription.
**Companion image:** [tmg_spectrogram.png](tmg_spectrogram.png) (log spectrogram + RMS curve with section markers)

---

## 1. Technical facts

| Property | Value |
|---|---|
| Format | WAV, PCM 24-bit, 44.1 kHz, stereo |
| Duration | 4:08.00 (248.0 s) |
| Embedded artwork | 2000×2000 PNG: glowing embers/coals on black, "DYSTHYMIC · MO" in small spaced serif caps |
| Embedded tempo marker | Chapter titled "Tempo: 120.0" (DAW export metadata) |
| Detected tempo | **~131–132 BPM** (onset autocorrelation peaks 131.7 / 132.5; beat tracker 129–132). Steady for the whole track, with no tempo changes. |
| Key | **F minor** (Krumhansl correlation 0.69. The next candidate, C♯/D♭ major, scores 0.47). Tuning is A=440 (0 cents offset). |
| Integrated loudness | **−7.2 LUFS** |
| Loudness range (LRA) | 8.5 LU (−12.7 to −4.2 LUFS) |
| True peak | **+1.1 dBTP** (over 0 dBFS) |
| Sample peak | 0.0 dBFS. **353,145 samples at or above full scale** (~1.6% of all samples) |
| Crest factor | 8.9 dB |
| L/R correlation | 0.79 (mostly centred, with a moderate stereo image) |

> **Tempo note:** The 120 BPM in the metadata may just be the DAW project default. The audio itself pulses at ~132 BPM. Check this against the session if it matters (for example, for synced visuals).

---

## 2. Structure (timeline)

Sections were found from beat-synchronous chroma/MFCC segmentation (boundaries at 0:14.6, 0:44.2, 2:08.1, 2:40.9, 2:47.7, 3:24.6, 3:31.5) and checked against the spectrogram and energy curve.

| Time | Section | What the signal shows |
|---|---|---|
| **0:00–0:44** | **Intro: pulse & dread** | Nearly **mono** (side/mid energy ≈ 0.01). 66–75% of the energy sits below 150 Hz. The RMS swings hard between about −30 and −5 dB, which looks like a gated or side-chain pumping pulse. **Full-spectrum dropouts** (hard cuts to silence) at about 0:14 and 0:24 act as stutter or gate edits. The pitch content is a tight chromatic cluster **F–F♯–E–G**, and the bass alternates **F♯1 ↔ F1**. This semitone rub (the Phrygian ♭2) is the main dread motif. A segment boundary at 0:14.6 marks a small change of texture inside the intro. |
| **0:44–1:27** | **Section A: melody enters** | The stereo image widens suddenly (side/mid goes from 0.01 to 0.15–0.30). A **stepwise descending bass line** appears in the 60–100 Hz range, and **sustained melodic lines** appear around 180–450 Hz. Energy settles at about −13 dB RMS, and the pulse becomes a steady bed rather than gated hits. The harmony moves to F, G♯/A♭, D♯/E♭ and C♯/D♭, so F minor is now clear. |
| **1:27–2:07** | **Lift / second A** | Louder (about −11.7 dB RMS) and brighter (spectral centroid rises from about 1.3 kHz to 1.8 kHz). The same descending bass figure repeats with more upper-register content. Around **1:55–2:04** there are **gaps and dropouts**, then a **broadband noise burst / riser** (energy above 5 kHz jumps from 0.5% to 5.8%, and the centroid reaches 3 kHz). This is the transition hit. |
| **2:07–2:47** | **Breakdown: filtered** | Drums and transients drop out (onset density near 0). The top end is **cut off almost completely**: the centroid falls to about 220 Hz, then a **low-pass filter sweep opens slowly** over about 40 s (centroid 224 → 551 → 809 → 1124 → 1298 Hz). This is the **widest** part of the track (side/mid 0.37). The bass follows the clearest progression in the song (see §3). |
| **2:47–3:31** | **Climax** | The loudest section (peak about −10.8 dB RMS) and full spectrum. The breakdown progression continues with the full arrangement and drums back in. A boundary at 3:24.6 marks a final variation before the outro. |
| **3:31–4:08** | **Outro: fade** | A long fade of about 35 s (−12 → −16 → −24 → −31 → −47 dB). The bass returns to an **F1 pedal**, and the pitch content goes back to the **F–F♯–G–E cluster** from the intro. The track ends where it started, which bookends it. Digital silence from about 4:05. |

**Shape in one line:** a tense mono pulse widens into melody, lifts, gets cut off by a noise hit, goes under water in the filtered breakdown, climbs back up to the climax, and fades back into the opening dread.

---

## 3. Harmony & melody

- **Tonal centre: F minor**, with strong **Phrygian colouring** from the persistent F/G♭ (F♯) semitone in the intro and outro bass and chroma. The ♭2 against the tonic is the defining sound of the track. It makes the opening and closing feel uneasy rather than simply sad.
- **Chroma profile** (normalised): F 1.00 · F♯ .58 · E .52 · G .54 · C♯ .57 · D♯ .51 · C .44 · G♯ .44 · A♯ .40 · D .33 · A .26 · B .21. The tonic dominates, with heavy weight on its chromatic neighbours (E, F♯).
- **Breakdown and climax progression** (bass roots, about 4 s per chord, looping):
  **F → E♭ → D♭ → B♭** ≈ **i – ♭VII – ♭VI – iv** (Fm – E♭ – D♭ – B♭m)
  This is a descending minor progression in the same family as the Andalusian cadence. It explains why the breakdown and climax sound more "resolved" and emotional than the chromatic intro.
- **Section A** uses a **stepwise descending bass line** (clearly visible in the spectrogram as a staircase between about 60 and 100 Hz). The upper melodic lines move mostly by step, with sustained notes.
- Some windows put D♭ (C♯) on top, which accounts for the secondary key reading of D♭ major. That is the ♭VI, which carries a lot of weight in the progression.

---

## 4. Sound design & production

- **Low-end-dominant mix:** 45–80% of the energy is below 150 Hz in most sections. The sub fundamentals sit around F1 (43.7 Hz) and F♯1 (46.2 Hz). The track is built on the bass and sub.
- **Use of space:** a mono intro, a wide verse, a widest breakdown, and a centred, narrowing fade-out. The stereo width follows the emotional arc.
- **Edits as rhythm:** hard full-band dropouts (0:14, 0:24, about 1:55–2:04) work as dramatic "breaths" or glitches.
- **Transitions:** a noise riser or crash at about 2:00 sets up the drop into the breakdown. The breakdown's long low-pass sweep is the main tension-building device before the climax.
- **Brightness** stays fairly dark overall (centroid usually 1.2–1.8 kHz). The only bright moment is the transition noise, which suits the embers-in-the-dark artwork and the album title (*dysthymia*: persistent low-grade depression).

---

## 5. Mastering observations (actionable)

1. **Very loud:** −7.2 LUFS integrated. Streaming services will turn it down (Spotify, YouTube and Tidal by about 7 dB to −14; Apple Music by about 9 dB to −16). After normalisation it will sound **less dynamic than quieter masters at the same playback level**.
2. **Clipping:** a true peak of **+1.1 dBTP** and about 353k samples at full scale mean hard clipping or limiting into 0 dBFS. Expect **intersample overs and added distortion when encoded to AAC/MP3/Opus**.
3. Crest factor 8.9 dB, which is compressed but keeps some punch. LRA 8.5 LU comes mostly from the arrangement (breakdown and fade), not from micro-dynamics.
4. **Suggested release master:** limiter ceiling at **−1.0 dBTP** (true-peak mode). Consider backing off to about −9 to −10 LUFS. Little loudness is lost after normalisation, and transient clarity and low-end definition should improve.

---

## 6. Data appendix: 8-second windows

`t | RMS dB | centroid Hz | side/mid | top chroma | onsets/s | %<150 Hz | %>5 kHz`

```
0:00  -19.4  1461 0.01 F# F E D    5.1 66 0.5
0:07  -18.5  1564 0.01 F# F E G    4.5 74 0.4
0:15  -17.0  1424 0.01 F F# E G    4.6 75 0.6
0:23  -17.7  1606 0.02 F F# E G    4.8 73 0.6
0:31  -17.3  1756 0.03 F F# E D#   5.5 71 0.6
0:39  -15.2  1450 0.15 F F# G# E   5.0 48 0.3
0:47  -13.4  1367 0.15 F G E F#    4.6 37 0.3
0:55  -13.3  1377 0.20 F G# G D#   4.4 45 0.3
1:03  -12.8  1271 0.14 F C# A# E   4.1 58 0.2
1:11  -14.1   918 0.30 F G G# D#   3.8 46 0.1
1:19  -14.5  1154 0.26 F C# E C    2.5 34 0.2
1:27  -11.6  1792 0.12 F D# G F#   3.9 50 0.4
1:35  -11.8  1832 0.10 F A# C# F#  4.2 60 0.5
1:43  -12.2  1831 0.12 F D# C# F#  3.9 61 0.5
1:51  -13.7  2287 0.05 F A# C# F#  4.0 77 0.7
1:59  -16.6  3068 0.02 F F# E G    2.2 58 5.8
2:07  -18.5   224 0.37 C# D# A# D  0.0 83 0.0
2:15  -18.3   551 0.28 F A# D# C   1.4 63 0.0
2:23  -15.3   809 0.16 C# A# C D#  0.8 64 0.0
2:31  -14.6  1124 0.17 C F D# A#   0.2 48 0.1
2:39  -12.6  1298 0.11 C# A# F C   0.1 63 0.1
2:47  -11.6  1583 0.10 F G F# E    2.8 34 0.3
2:55  -11.2  1685 0.12 F G# A# C#  2.1 42 0.3
3:03  -10.8  1594 0.12 F G D# E    3.0 35 0.2
3:11  -11.0  1611 0.10 F A# C C#   2.6 53 0.3
3:19  -11.8  1757 0.10 C# C D# F   2.6 57 0.4
3:27  -12.1  1777 0.09 C# C F A#   3.4 48 0.5
3:35  -16.4  2083 0.07 F F# G G#   4.5 53 1.3
3:43  -23.9  2363 0.05 F F# G E    4.2 57 1.6
3:51  -31.4  2298 0.05 F F# G# E   4.4 55 1.8
3:59  -46.6  1768 0.03 F F# G G#   1.9 49 1.8
```

Bass root per 4 s (CQT, C1–B3):
`F♯ F♯ F♯ F F F♯ F F F F F F F F F F♯ F A♯ F F F♯ F F D♯ A♯ A♯ F C♯ A♯ F F F D♯ C♯ A♯ F C♯ A♯ F D♯ C♯ A♯ F E C♯ A♯ F C♯ A♯ C F C♯ C♯ F F F F F F F F F♯ D`

### Reproducing
Scripts are in the session scratchpad (they may be cleared). Use Python 3.13 with librosa, soundfile, scikit-learn and matplotlib. The pyenv 3.10 scipy build crashes on this macOS (dyld `__thread_bss` error), so use a Homebrew `python3.13` venv instead. Loudness: `ffmpeg -i <file> -map 0:a -af ebur128=peak=true -f null -`.

---

**Corrections 2026-12-04 00:25 IST** (from the phase 0 measurements in `reports/phase_0.md`, re-checked independently against the WAV):
- **Tempo:** a steady **132.0 BPM** for the whole track. No test finds a 120 BPM grid in the audio, so the "Tempo: 120.0" marker doesn't describe it.
- **Dropouts:** the second full dropout is at **0:28.1–0:29.1**, not 0:24. At 0:22.7 and 0:24.5 there are only dips of about 60 ms. Around 2:00 the gaps are short (60–100 ms) at 1:59.5, 2:01.1, 2:01.3 and 2:03.2.
- **Noise burst:** at **2:04–2:08**, straight into the breakdown, not at about 2:00.
- **Chord steps:** **3.62 s** each (8 beats at 132 BPM), not about 4 s. The same loop also appears in section A (1:02–1:13) and the lift (1:31–1:56).
