# "Today's Modern Graves": what each stem does

**Analysed:** 2026-12-04, by signal analysis of the eleven stems exported from GarageBand (copies in `stems/audio/`). Nobody listened. Notes and roles are measurements plus interpretation.
**Chart:** [stems/stems_by_bar.png](stems/stems_by_bar.png). **Scripts:** `stems/analyze_stems.py`, `stems/summarise.py`, `stems/deeper.py`, `stems/chart_stems.py`. **Data:** `stems/features.npz`, `stems/drum_hits.npz`.

## The grid

- Tempo is **132.00 BPM** exactly (fit on the drum hits). One bar = 1.818 s. Bar 1 starts at 0.15 s.
- Every part on the whiteboard starts on a bar line, in blocks of 4, 8 or 16 bars:

| Part (whiteboard) | Bars | Starts (bar line) | Whiteboard time |
|---|---|---|---|
| "It's a build", first third | 1–8 | 0.15 s | 0:00 |
| "something diff" | 9–16 | 14.70 s | 0:15 |
| "something more" | 17–24 | 29.24 s | 0:29 |
| "Calm vocals" | 25–40 | 43.79 s | 0:44 |
| "Bridge" | 41–48 | 72.88 s | 1:12 |
| "Chorus" | 49–64 | 87.42 s | 1:28 |
| "Intro like build" | 65–68 | 116.52 s | 1:56 |
| "Complete vibe switch" | 69–76 | 123.79 s | 2:04 |
| "Vocals come in" | 77–92 | 138.33 s | 2:18 |
| slow build, 2nd part | 93–100 | 167.42 s | 2:47 |
| slow build, 3rd part | 101–116 | 181.97 s | 3:03 |
| "Outro fade out" | 117–end | 211.06 s | 3:31 |

Earlier I matched the whiteboard times to the nearest loud hit; six of those were 0.3–1.3 s off the bar line (15.03, 44.02, 71.89, 87.89, 115.99, 183.26). The bar lines above replace them.

## Each stem

| Stem | Plays | What it is (measured) |
|---|---|---|
| **drums** | 0:00–1:59, two fills at 2:00 and 2:02, 2:46–3:46 | Three kinds of hit. **Low thumps** (70% of energy under 80 Hz): none in bars 1–7, enter at bar 8, two a bar in the chorus, three to four a bar from 2:47. **Mid hits**: there from bar 1, three a bar. **Bright ticks**: bars 17–66 only (0:29–2:00), a few strays later. Bar 16 is silent (0:27.8–0:29.2). Thins out over bars 35–40, stops for bars 45–47, **absent for 24 bars (2:04–2:47)**. Centred. |
| **percussion** | 1:28.8–1:58.2 | Chorus only. Mid/high (250 Hz–8 kHz), dead centre, about one hit a second, tightly on the grid. |
| **bass** | 0:00–3:27 | Under 250 Hz (91%). Bars 1–68: short pulses, about four a second (F1/F♯1 in the build; an octave-jumping line F–E♭–D♭–B♭ in the chorus). **From bar 69 (2:04): no re-attacks at all, one held note per two bars, looping F → E♭ → D♭ → B♭.** Stops at bar 114, before the outro. |
| **synth** | 0:29.7–1:56.8, 2:03.8–3:45.7 | 60 Hz–2 kHz, the widest stem in stereo up to the chorus. Fades in very quietly through bars 17–23, full from bar 25. Silent for bars 66–68. **Comes back dark at 2:04 (about 300 Hz) and opens steadily to about 1 kHz by 3:00**; also narrower in stereo from there. Notes centre on F with C, D♭, A♭. |
| **SFX** | four events | 0:29.4 short hit (start of bar 17). 1:25.5–1:28.8 swell peaking at 1:27.8 (into the chorus). 1:55.9–1:58.4 bright burst (into "Intro like build"). 2:57.1–2:57.6 short hit. Wide in stereo. |
| **vocal 1** | 0:43.8–1:12.5, 1:26.8–1:55.8, 2:24.9–3:37.4 | The lead. Low register, C3–G♯3, dark (99% of energy under 1.5 kHz). Sits around G3 in "Calm vocals" and the chorus; drops to an almost one-note C♯3 line at 2:25; back up to G3 at 2:47; C♯3 again from 3:02. |
| **vocal 2 + vocal 4** | 1:12.0–1:27 | The bridge pair, only there. Same notes 86% of the time (F, G, A♭, E): a double. |
| **vocal 3** | 0:43.6–1:12.7, plus single chops at 0:23.8, 0:30.9, 0:34.4, 0:39.9 | The lead's double in "Calm vocals" (same note 77% of the time), cut into eighth notes (4.6 onsets a second). |
| **vocal 5** | 2:24.8–3:17, scattered to 3:25 | Second voice beside the lead: same note about half the time, a fifth above some of the time. |
| **instrumental** | 0:00–4:04 | The bounce of everything but the voices. After 3:45 it carries a low pulse on F1 that fades to 4:04; the drum, bass and synth stems are silent by then. |

Stem loudness is not comparable between files (each export is at its own level; percussion is about 14 dB hotter in its file than in the mix, SFX 4 dB, vocal 3 about 6 dB). Timing lines up to the sample.

## What changes at each part (facts, not choices)

- **Bars 1–8:** bass pulse + mid drum hits. Nothing else.
- **Bar 8/9:** the low drum thump enters.
- **Bar 16:** one bar of silence. **Bar 17:** SFX hit, bright ticks start, synth begins fading in, first vocal chops.
- **Bar 25 (0:44):** lead voice + its chopped double, synth at full level and wide.
- **Bars 41–48 (bridge):** different pair of voices; drums thin, then stop for three bars; swell into the chorus.
- **Bars 49–64 (chorus):** the only place the percussion plays; busiest drums (about nine hits a bar); lead voice alone.
- **Bars 65–68:** bright burst, synth out, two drum fills, bass only.
- **Bar 69 (2:04):** drums gone for 24 bars; bass turns from pulses to held notes; synth returns dark and starts opening.
- **Bar 77 (2:18):** the synth becomes more active (onsets 0.7 → 2.6 a second). The voices themselves enter at **bar 81 (2:25)**, lead + second voice.
- **Bar 93 (2:47):** drums back, heavier on low thumps, almost no bright ticks.
- **Bar 101 (3:02):** lead drops to its low line again; second voice thins out and is gone by 3:25.
- **Bar 114 (3:27):** bass stops. **Bar 117 (3:31):** outro. **Bar 125 (3:45):** drums and synth stop; the low pulse runs on to 4:04.

## Uses for the visualiser

- Clean drivers per layer instead of guessing from the full mix: low thumps, mid hits and bright ticks as separate hit lists; voice presence (lead, double, pair, second voice); the synth's brightness as a slow curve; the bass's note changes every two bars from 2:04; the four SFX events as one-off cues.
- Hand-overs belong on the bar lines in the table above.
