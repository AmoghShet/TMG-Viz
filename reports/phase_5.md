# Phase 5 report (overnight step 3): the whole song on one timeline, and a 540p preview

**Written:** 2026-12-04 06:10 IST · **Builder session** · Brief: `briefs/overnight_step3_full_song.md`. Time box about 45 minutes.

## Status

- **The whole song plays on one timeline.** The 540p preview, 4:08 with sound, is in both orientations:
  - `out/full/preview_540p_16x9.mp4`
  - `out/full/preview_540p_9x16.mp4`
- **Rendering:** all 7440 frames at 37 ms per frame (4.6 minutes).
- **Stateless:** any frame comes out the same rendered on its own. A frame inside a crossover (43.9 s) and one in the breakdown (150 s), each rendered in two separate processes, are byte-identical.
- **The breakdown now opens on a few sharp specks on black,** at 127.5 s.
- **Single-look patches still work** through `[look] active`. V4 with the bass layer off is r04 on 600 of 600 frames, and V1 on/off is C and A on 300 of 300, both orientations (`out/full/proofs_log.txt`).
- **Snapshot:** `snapshots/20261204_0609_timeline_preview`.
- The 1080p render has not been started, as asked.

## What I built

- **`viz/timeline.py`** (`Timeline`), used when `[look] active = "timeline"`.
- **`[[timeline]]` in `viz/timeline.toml`.** Each section has:
  - `start`;
  - `look`;
  - `set`: settings changed for that section, as keys relative to the look;
  - `crossover`: seconds the two looks mix before the section's first pulse; 0 = a hard cut at its start;
  - `fade` (optional): [from, to] to black.
- **How a frame is drawn:**
  - Each section's settings and pulse list are fixed at load.
  - A frame in a hand-over renders both looks and mixes their finished pictures with a smooth weight.
  - At most two looks' engines are alive at a time (`Engine.release()` is new), which keeps memory down: 124 MB of textures at 540p.
- **`render.py`** uses the timeline when `[look] active = "timeline"`. The full song is rendered from `out/full/full_song.toml`, which is `timeline.toml` with that one line changed, by `viz/dev/full_song.sh HEIGHT NAME`.
- **The live window plays one look at a time.** With `active = "timeline"` it stops with a clear message rather than crashing. Watching the whole song live is not built.

**Sections as built** (all of these are choices in the settings; see below):

| Start | Look | Section settings | Into it |
|---|---|---|---|
| 0:00 | V4 (r04, bass layer on) | — | — |
| 0:44 | V1 (centre flare on) | — | 0.6 s crossover landing on the first pulse, 44.177 s |
| 1:27.5 | V1, lift | `kick` 1.0 (was 0.7), `flash` 3.0 (was 2.5), `exposure` 0.13 (was 0.1) | 0.6 s, landing 87.793 s |
| 2:04.0 | V4, the noise burst | a burst placed at 124.943 s (`prism.burst.extra`, new) | 0.15 s, landing 124.943 s, V4's first pulse after 124.0 s |
| 2:07.5 | V2 (cold colours) | — | hard cut: the noise burst ends exactly at 127.5 s |
| 2:47.5 | V3 | — | 0.6 s, landing 167.52 s |
| 3:31.5 | V4, outro | `pulse.min_gap` 0.3 (fewer re-forms, so slower) | 0.6 s, landing 211.51 s; fades to black 225–245 s |

- **Black on dropouts:** the existing silence cut, the same in every look, is hard with no fade. In this song it covers 0:14.07–14.59, 0:22.70–22.76, 0:24.51–24.56, 0:28.07–28.24, 0:28.57–29.14, 1:59.53–1:59.61, 2:01.14–2:01.20, 2:01.34–2:01.43, 2:03.16–2:03.25, and from 4:04.08 to the end. No section change falls inside a dropout, so no hand-over needed to be a cut for that reason.
- **The bright opening of the breakdown, fixed at the source:**
  - The song's brightness falls from about 4400 to 270 at exactly 127.5 s, when the noise burst ends.
  - V2's brightness curve had a 1 s release, which carried the burst into the breakdown. It is now 0.1 s.
  - V2 also gets an explicit opening, `glitter.open = [127.5, 128.5]`: fill and softness follow their curves only once it has run.
  - Together these make the section open on a few sharp specks, which also improves the single-look V2 patch.

## What I see on the contact sheet (`out/full/preview_contact_every_2s_16x9.jpg` and `_9x16.jpg`, one frame every 2 s)

- **Intro (0–42 s):** V4's strings, fans and re-forms on the pump. The 0:28 dropout shows as a black tile. In the 16:9 view V4 lies on its side (horizontal strings, a vertical horizon), because the 9:16 view is the master turned.
- **A (44–86 s):** V1's haze with its centre flares and arms. Calm and violet with warm touches.
- **Lift (88–122 s):** V1 again, a little brighter. **By eye it barely differs from A**; the denser, bigger-kick settings are too mild to read on a contact sheet.
- **Noise burst (124–127 s):** V4's white burst of rays at 124.9 s, then V4's strings.
- **Breakdown (128–166 s):** opens on scattered specks on black, then fills and softens as the filter opens, with a new scene each bar. **The later scenes go very bright and pale grey.** The palette's "blue" entry is close to white, and the full bokeh field is the brightest picture in the song.
- **Climax (168–210 s):** V3's saturated blue and violet sheets, flashing.
- **Outro (212–245 s):** V4 again, sparser, fading to black by 4:05; black to the end.

**Joins** (`out/full/section_changes/`, 24 consecutive frames across each change, both orientations):
- intro → A, A → lift, breakdown → climax and climax → outro mix over 0.6 s, without a jump.
- lift → noise burst is a quick 0.15 s mix into the burst.
- noise burst → breakdown is a hard cut from V4's strings to the specks on black.

## Time per 1080p frame, and the estimate for the full render

| Look | ms per 1080p frame (render + read, median of 8) |
|---|---|
| V4 (intro, burst, outro) | 94–109 |
| V1 (A, lift) | 130–131 |
| V2 (breakdown) | 60 |
| V3 (climax) | 126 |

Whole song: about 13.7 minutes of rendering for one pass. Both orientations come from the same render (two encodes side by side), and HEVC encoding at 1080p added roughly 15% in earlier clips, so expect about **16–20 minutes** for both 1080p files.

The 540p files are 1.2 GB each, because the export bitrate in the settings is the 1080p one. The 1080p files will be about the same size per minute.

## What is rough

1. **The lift reads like A.** It needs a stronger difference (more kick, density or flash) if the user wants it to feel like a lift.
2. **Late breakdown scenes** are bright and pale grey, the brightest stretch of the song.
3. **V4 in 16:9 is sideways.** This follows the rotation rule; whether the 16:9 version should rotate V4 back is the user's call.
4. **The noise-burst section** begins at V4's first pulse after 2:04.0, which is 2:04.94. So the first 0.9 s of the noise burst is still V1.
5. **The hand-overs are plain picture mixes,** with no morph between looks (as briefed).
6. **No live playback of the whole song.** Single looks only.

## Choices the user may want to change (all in `viz/timeline.toml`)

- **Section placements and looks** (PLAN §8 as briefed).
- **Lift settings:** `kick` 1.0, `flash` 3.0, `exposure` 0.13.
- **The noise-burst V4 section** (start 124.0 s, burst at 124.943 s), and whether V4 should take over for the burst at all.
- **Crossover length:** 0.6 s, and 0.15 s into the burst.
- **The hard cut at 127.5 s.**
- **Breakdown opening:** `glitter.open` 1 s; brightness curve release 0.1 s.
- **Outro:** `pulse.min_gap` 0.3 for slower re-forms; fade 225–245 s.
- **Breakdown colours:** the cold list, including the pale near-white blue entry.
