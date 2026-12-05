# How the four references move: every-frame study

**Written:** 2026-12-04 01:52 IST.
**Method:** every frame of every clip was decoded and measured with `study.py` (V2 also with `v2_scenes.py`). Nothing was sampled. I then read sheets of consecutive frames (every frame in a window, time-labelled) for the windows listed per clip. Numbers cover all frames; my descriptions of shapes come from the sheets I read, which are named.
**Limits:** I can't watch motion or hear the music. V3 and V4 have no audio, so nothing can be said about how they follow sound. Clips are 30 fps; our render is 60 fps, so "5 frames" here is 10 of ours.

Terms used below:
- *Fine-structure similarity*: how alike two frames are once brightness is ignored (1 = identical detail, 0 = unrelated).
- *Re-form*: a frame where the detail changes sharply compared with the frames around it.
- *Short-side*: the frame's shorter edge, used as the unit of distance.

## 1. What all four share

**None of them drifts smoothly. Each one changes hard about five times a second and is calm in between.**

| | V1 | V2 | V3 | V4 |
|---|---|---|---|---|
| Hard changes per second | 4.6 | 5–6 (exposure flutter) | 5.3 | 5.0 |
| Gap between them (frames at 30 fps) | 5–7, regular | 5–9 | 5–6, regular | 3–10, irregular |
| What changes | smoke re-forms, brightness flares | whole-frame exposure | whole-frame exposure, crossing blows out | fibre shapes re-form, arms flare |

For scale: an eighth note in "Today's Modern Graves" (132 BPM) is 0.227 s, which is 4.4 per second. The song's own pulse sits at the references' rate.

This is the main thing my first-pass analysis missed, and it is the "liveliness" a steady drift can't give.

## 2. V1 Nebula cross (412 frames, has audio)

Sheets read: `v1_reference_24_consecutive_frames.png`, `v1/` windows.

- **Kick and settle.** Similarity to the next frame drops to about 0.80 for 2–3 frames, then sits at 0.93–0.97 for about 4 frames. Repeats every 0.2 s (also strong at 0.43 s).
- After 0.5 s a quarter of the fine structure is left (0.25), and the same after 1 s and 2 s (0.26, 0.23). That lasting quarter is the fixed core and cross; the smoke itself is fully replaced within half a second.
- **Cross arms** flare and die separately. Each half-arm: 0.7–1.5 flares per second, 8–17 frames wide, absent 20–34% of frames. Up and down arms move together loosely (r=0.49); left and right don't (r≈0).
- **Core** never goes out. It swells slowly (about 0.7 swells per second).
- **Sound.** The slow part of brightness follows loudness about 300–400 ms late (r=0.60). The fast kicks come at the music's pulse rate (picture 0.200 s, music 0.213 s) but I could not tie them frame by frame to loudness (r≈0). What triggers each kick is unknown.
- Colour jumps between lavender, amber and blue about 11 times a second.

## 3. V2 Bokeh rain (1,254 frames, has audio)

Sheets read: windows at 7.5, 13.0, 18.2, 25.4, 28.6, 32.2 and 37.0 s, the every-12-frames overview, the time-slice.

**It is not one drifting particle field. It is about 20 separate scenes cut together.**

- **Cuts.** 20 cuts in 42 s. A typical scene lasts 1.8–2.3 s (about one bar of its music). Exceptions: a run of four quick cuts at 7.3–8.6 s (0.33–0.53 s apart) as the brightness first rises, and one long hold of 7.6 s at 14.6–22.2 s. Some changes are 4-frame dissolves, most are hard cuts.
- **Scene types** (from the sheets): fixed dark vertical bars with sparkle behind them; an open field of bokeh; and frames mirrored top-to-bottom, like a kaleidoscope (24.2–28.9 s, where left-right mirror similarity reaches 0.96 and top-bottom 0.95). Each scene has its own colour.
- **Churn and settle after every cut.** Right after a cut the picture changes heavily frame to frame, then calms over about 1.2 s. Change to next frame: 0.55 at the cut, 0.34 after 0.6 s, 0.13 after 1.2 s. The same decay shows with fine detail blurred away (0.30 → 0.016), so it is real movement, not compression. Once settled, the next frame is 89–95% similar.
- **Nothing travels.** Whole-frame slide is about 0.01 short-sides per second. Tile movement has no preferred direction (right 23%, down 25%, left 22%, up 29%). The "rain" in my first description was wrong.
- **Exposure flutter.** The whole frame brightens and dims every 5–9 frames. Depth is large: the fast swing is 0.4–1.9 times the local average, and in the first 7 s the frame goes fully black between pulses. For the first 18 s this follows the music's own fast loudness swings with no delay (r=0.5–0.8). Later it doesn't (r≈0 from 27 s).
- **Correction to an earlier number.** I had reported brightness trailing loudness by 200 ms. The match at 0 ms is equally good (r=0.49 both). The pulse repeats every 0.2 s, so the 200 ms figure was the next pulse along, not a delay.
- **Louder means softer.** Sharpness falls as loudness rises (r=−0.47). The clip is sharpest when dark and quiet: tiny sharp specks on black at 2–3.5 s and again at 40 s. The bright middle is soft and bloomed.
- **Colour by scene:** violet and magenta (0–5.5 s), red-orange (5.5–14.6 s), yellow-olive (14.6–30.9 s), green (30.9–33.2 s), blue (33.2–34.7 s), violet and magenta (34.7–39.5 s). Warm hues cover about 60% of its length.

## 4. V3 Silk ribbons (200 frames, silent)

Sheets read: windows at 2.0 and 4.4 s, the every-2-frames overview.

**The ribbons barely move. The clip is a held shape that flashes.**

- **Flashes.** 34 flashes in 6.6 s, one every 5 or 6 frames without a miss (average 0.19 s). Brightness jumps to its peak in 1–2 frames and falls most of the way back in 2–3.
- Each flash lifts mean brightness from a floor of 0.28 to 0.40–0.66, and the peaks grow through the clip (about 0.45 early, 0.60 late). The place where the ribbons cross blows out to white, and sharpness dips on the same frames.
- **Between flashes** the next frame is 98% similar. The shape evolves slowly in place: 64% of fine structure survives 0.5 s, 41% survives 1 s, 20% survives 2 s. None of that change is sliding (movement explained by sliding: 0.00).
- Colour stays azure with pink. No colour swings.
- The "fastest motion of the four" figure in my first analysis measured the flashing, not movement.

## 5. V4 Prism cross (960 frames, silent)

Sheets read: windows at 4.4, 9.6, 20.3 and 22.4 s, the time-slice.

**It is dark and sparse, but it is not calm. My first description ("the most restrained", "slow morphing") was wrong about its motion.**

- **The shapes keep re-forming.** 5 re-forms per second, at irregular gaps of 3–10 frames. In the sheets a shape holds for roughly 4–10 frames and turns into the next over 1–2 frames: curtains of vertical shafts, a triangular fan above the horizon line, an inverted fan below it, a pyramid above and below, a tilted streak, a bare thin cross.
- Only the centred cross and the horizon line persist: 36% of fine structure is left after 0.2 s, then it stays flat at about 26%.
- The fans hang off the horizontal line and are roughly mirrored left to right (0.76). What is above the line differs from what is below it.
- **Cross arms.** Each half-arm flares about twice a second, 6–7 frames wide, and is absent 30–41% of frames. The up-down pair and the left-right pair pulse independently of each other (r=0.06); partners in a pair move together loosely (r=0.49 and 0.58).
- **Core** never goes out (it stays above 0.29 of its peak) and swells more slowly than the arms (about 22 frames wide).
- **Dynamics.** A quiet stretch at 15.9–18.6 s has half the brightness of the rest. Four sudden events at 4.87, 13.87, 15.07 and 20.80 s.
- **The big burst (4.87 s)** is one white frame of straight rays, then three frames of coloured afterglow (violet, then warm and green fringes), gone within five frames. The 20.80 s event is a thin bright off-axis streak that lasts about six frames.
- No steady rhythm (strongest repeat r=0.37).

## 6. Frame rate (added 2026-12-04 01:54 IST)

Checked with `framerate_check.py` on every frame. All four files are 30 fps. If the pictures had been made at 24 fps, one frame in every five would repeat the one before (20%, in a regular pattern).

| | Frames that repeat the one before | Where |
|---|---|---|
| V1 | 9 of 411 (2%) | all in the first 0.3 s, a frozen opening |
| V2 | 13 of 1,253 (1%) | scattered, in settled holds |
| V3 | 18 of 199 (9%) | irregular, in the still gaps between flashes |
| V4 | 0 of 959 | |

So the pictures are new on every frame at 30 fps. The stepped, low-frame-rate feel is real, but it comes from the content: the picture holds nearly still for 4–6 frames and then jumps (section 1). I can't rule out that a clip was made at another rate and smoothly converted before upload; there is no sign of it.

## 7. What this changes

See `PLAN.md` (§3, §6.8, §7, §8, §10, §13), updated the same day.
