# Phase 2c report: the V3 look (silk ribbons), overnight step 2

**Written:** 2026-12-04 05:24 IST · **Builder session** · Brief: `briefs/overnight_step2_v3_v2.md` (V3 part). Time box about 45 minutes, used.

## Status

V3 is built as its own look, `[looks.v3.*]`, on V1's flame generator with no new generator.
- **Close to V3:** it holds its shape and flashes on every pulse, and dense crossings blow out to near-white on the flash. A new arrangement comes on each chord change, morphing over a few frames.
- **Still off:**
  - the fibre grain is softer than V3's;
  - the sheets run nearer vertical than V3's two diagonal crossing ribbons;
  - the frame is fuller and bluer than V3, with less dark area and violet-blue where V3 has cyan-azure.
- **Patches**, 167.5–187.5 s with sound, 1080p, both orientations, in `out/patches/v3/`:
  - `v3_167.5-187.5_{9x16,16x9}.mp4`, the main patch;
  - `v3_calmer_167.5-187.5_{9x16,16x9}.mp4`, flash depth half (`drive.flash` 3.0 against 6.0), settings only;
  - the sheet beside them, `v3_reference_vs_r02_vs_r03_sheet.jpg`.
- **Snapshot:** `snapshots/20261204_0523_V3_r03`.

## What I built

- **Generator:** the flame, held nearly still.
  - No advection (`flow` 0) and no colour zones; colour comes from the transforms, between V3's azure and pink.
  - Slow drift (0.25 phase per second) and no kick on pulses, so the shape holds and evolves in place.
  - Thin sheets (`anisotropy` [0.02, 0.4]), mostly sharp points (`haze_share` 0.2), small per-step jitter (`soft` 0.015). Seed 7, picked from the survey.
- **Flash on every pulse:** `drive.flash` 6.0, up in about a frame and down over 2–3 (`flash_attack` 0.02 s, `flash_decay` 0.07 s).
  - Its strength follows the pulse.
  - The bass layer is on (light 1.0, no swell), so bass notes add weight.
  - Dense crossings blow out because the density log is low (5.0), so dense light is not compressed.
- **Flashes grow through the section:** new setting `drive.flash_ramp = [167.5, 211.5, 1.0, 1.5]`, which raises flash depth from ×1 to ×1.5 across the climax.
- **A new arrangement on each chord change:** new setting `drive.chord_kick` 1.2 with `chord_decay` 0.08 s. A phase jump at each chord time in the features (171.4, 178.4, 182.1, 185.9 s … in the climax) morphs the flame into a new shape over a few frames.
- **Engine additions** (both zero, and so identical, for V1 and V4): `drive.chord_kick` and `chord_decay`; `drive.flash_ramp`. A V1 still is byte-identical after the change, and the V1 and V4 proofs at the end of step 2 cover it.
- **Palette:** `palettes/v3.json`, sampled from V3 with `compare.py palette`.
- **Lens:** less bloom veil (gains 0.4 / 0.6 / 0.6); a weak streak (gains 2 / 1, threshold 0.5), since V3 has only a few faint horizontal streaks. The hatch, grain, dust and hairlines are as in V1.

## How I worked

**Survey** (`out/phase2/v3/survey/`):

| Sheet | What I saw | Decision |
|---|---|---|
| survey_01 (four seeds) | Seeds 3 and 11: compact blobs. Seed 5: star-like crossings that look computer-made. Seed 7: full frame, diagonal pink and azure ribbons, too soft. | Seed 7 |
| survey_02 (seed 7 variants) | Thinner sheets (C) are the most filamentary. | C |

**Rounds** (`out/phase2/v3/rounds/r01`–`r03`; 167.5–187.5 s at 720p, both orientations; sheets V3 | best earlier | new, every 0.2 s from 2.0 s, plus 12-frame runs across a flash and across the chord change at 178.4 s):

| Round | What I saw |
|---|---|
| r01 | Holds its shape like V3, and re-arranges on the chord change. Flashes barely show, nothing blows out, and the colour is lavender. |
| r02 | `flash` 6, `vibrancy` 3. Saturated blue-violet. The flash brightens the whole frame, but there is still no white crossing. |
| r03 (chosen) | `density_log` 5, `exposure` 0.05. Crossings go near-white on the flash and fall back in 2–3 frames. Between flashes the frame holds. |

**Guard rails** (main patch, every frame, 9:16):

| | V3 | Ours |
|---|---|---|
| Mid-size detail left after 0.2 / 0.5 / 1 / 2 s | 0.96 / 0.82 / 0.59 / 0.30 | 0.96 / 0.86 / 0.70 / 0.32 |
| Fast brightness swing | 0.56 | 0.64 (calmer patch 0.55) |
| Mean brightness | 0.39 | 0.27 |
| Near-black share | 0% | 10% |
| Saturation of lit pixels | 0.44 | 0.72 |
| Frame to next | 0.98 between flashes | 0.990 median |

Files: `out/phase2/v3/coarse_main.txt`, `coarse_calmer.txt`, `study_main.txt`.

## What still differs from V3, ranked

1. **Grain.** V3's sheets show fine strands along the flow. Ours are stipple on soft sheets. It is not a clean gradient, but the grain is weaker than V3's.
2. **Composition.** V3 is two large ribbons crossing on a diagonal, with a dark top-right. Ours are near-vertical sheets filling the frame, without V3's dark areas.
3. **Colour.** Ours is more saturated and more violet (0.72 against 0.44). V3 is cyan-azure with pink.
4. **Brightness.** Ours is darker overall (0.27 against 0.39), while the flashes are a little deeper.

## What did not work

- Seeds 3, 5 and 11: blobs or star crossings.
- r01–r02: a whole-frame exposure flash without a blown-out crossing. It needed the lower density log.

## Open choices (settings)

- Flash depth (main 6.0, calmer 3.0).
- How much flashes grow through the climax (`flash_ramp` ×1 → ×1.5).
- `chord_kick` size, which sets how different each chord's arrangement is.
- Whether bass notes add to the flashes (the bass layer on V3, `light` 1.0).

## Update 2026-12-04 07:12 IST: step 5 improvement round (kept: closer by eye)

Brief: `briefs/overnight_step5_v3_v2_improve.md`. Time box about 30 minutes, used. **Result: closer to V3 than the step 2 state, so it is kept.** The main item, fibre grain, is in.

### What changed

- **A new generator, `ribbon`** (`viz/shaders/ribbon.vert`; V1's flame shader is untouched).
  - The flame at the song's phase is drawn as fibres. Each string of points is one chaos-game sample, laid along the sheet's local direction: where the last transform, with its variations, carries a small step along its long axis.
  - Each fibre holds its place for `life` 0.6 phase units (about 2.4 s at this drift) and fades in and out, so the shape holds between changes.
  - A chord change jumps the phase, so the fibres are drawn anew in a new arrangement.
  - Settings `[looks.v3.ribbon]`:
    - `life`;
    - `string_points` 32, `string_length` 0.06, `string_spread` 0.6, `string_jitter`;
    - `haze_share` 0.5 and `haze_blur` 0.02 (the translucent body of the sheets);
    - `light_radius` 0.8, `bright_spread` 0.8.
- **Mirror symmetry removed:** the julia and disc variations are off (julia's half-plane flip made frames symmetric).
- **Composition:** zoom 1.6 (was 0.6), so a part of the structure fills the frame as broad crossing ribbons. Seed 7 was picked again from three surveys (`out/phase2/v3/step5/survey_s01`–`s03`).
- **Light and colour:** `vibrancy` 1.3 (was 3.0), `exposure` 0.07 (was 0.05). Brighter and paler: azure, lavender and white rather than dark saturated blue-violet.

### By eye

Sheet: `out/patches/v3/v3_reference_vs_step2_vs_step5_sheet.jpg` (V3 | step 2 r03 | step 5).
- **Closer:** fibre grain along the sheets; diagonal ribbons crossing in an X; brighter and paler colour; dense crossings blow out on the flash.
- **Still off:**
  - loose fibre fragments clutter the frame like debris, where V3 is clean;
  - at some phases (around 171.5–172.5 s) the flame thins to a sparse arch over darkness;
  - the ribbons are less broad and continuous than V3's two sheets.

### Rounds

| Round | What I saw |
|---|---|
| s5_r1 | Fibres and crossing ribbons, but every frame re-ran the chaos game at the current phase, so the fibres shimmered: mid-size detail after 0.2 s was 0.36, against V3's 0.96. |
| s5_r2 (kept) | Fibres hold their emission phase for a life. |

### Guard rails (s5_r2, 720p)

| | V3 | Step 5 | Step 2 |
|---|---|---|---|
| Mid-size detail left after 0.1 / 0.2 / 0.5 / 1 s | 0.95 / 0.96 / 0.82 / 0.59 | 0.95 / 0.89 / 0.69 / 0.43 | 0.98 / 0.96 / 0.86 / 0.70 |
| Fast swing | 0.56 | 0.66 | |

### Files

- New patches: `out/patches/v3/v3_167.5-187.5_*.mp4` and `v3_calmer_167.5-187.5_*.mp4` (calmer = `drive.flash` 3.0).
- Step 2 patches moved to `out/patches/v3/superseded_step2/`.
- The climax chunk was re-rendered into `out/full/chunks_1080p_v2/` for the second full file.

## Update 2026-12-04 14:05 IST: step 6, V3 never re-arranges itself (kept)

Brief: `briefs/step6_v3_still.md`. **Result: one slow, continuous evolution from 167.5 to 211.5 s, with no shift anywhere in the section.** Only the shape's motion changed. Flashes, colour, the fibre look and the zoom are unchanged.

### What changed

| Setting | Step 5 | Step 6 | Why |
|---|---|---|---|
| `[looks.v3.drive] chord_kick` | 1.2 | 0.0 | the four re-arrangements (171.40, 178.33, 182.03, 185.90 s) were these chord jumps |
| `[looks.v3.flame] evolve_speed` | 0.3 | 0.04 | the transforms evolve 7.5× slower |
| `[looks.v3.flame] evolve_offset` (new) | 0 | -11.0 | which stretch of the flame's evolution the section shows (see below) |

- **Speed:** `drift` is unchanged (0.25 phase/s), because the grain, hatch and dust renew on the phase, and the fibre life (0.6 phase, about 2.4 s) is set in phase units too. So only the transforms were slowed, through `evolve_speed`.
- **New setting `evolve_offset`:** phase units added to the song phase before `evolve_speed`, done in `params.Flame.at` with no shader change. It is 0 for V1 and V4, and their proofs are still frame-identical.
  - It is needed because at the slow speed the 44 s section only travels a short stretch of the flame's evolution, so that stretch decides what the whole section looks like.
  - At 0 the section passes through sparse, debris-filled phases (178–195 s). At -11 it holds broad ribbons crossing in an X the whole way.
  - Survey: `out/phase2/v3/step6/survey_offsets.jpg`, nine offsets × nine times across the section.
  - When the section moves to another place in the song, the timeline section can re-set this value (`set = { "flame.evolve_offset" = … }`) to keep the same shapes.

### Checks

**`shift_check.py`** (every frame; `out/phase2/v3/step6/shift_check_step6.txt`): no shift (next-frame change above 0.05) in any clip, in either orientation.

| Clip | Shifts | Largest next-frame change |
|---|---|---|
| Whole section 167.5–211.5, 1080p | 0 in 44 s | 0.037 |
| Main patch 167.5–187.5, 1080p | 0 in 20 s | 0.037 |
| Calmer patch 167.5–187.5, 1080p | 0 in 20 s | 0.019 |
| Calmer, whole section, 720p check | 0 in 44 s | 0.019 |

**Guard rails** (`coarse_check.py`, whole section, 1080p, 9:16; step 6 is `out/phase2/v3/step6/coarse_whole_1080p_9x16.txt`):

| Still the same after 0.5 / 1 / 2 s | V3 reference | Step 6 | Step 5 |
|---|---|---|---|
| Big shapes | 0.99 / 0.98 / 0.94 | 0.98 / 0.97 / 0.91 | 0.83 at 1 s, 0.53 at 2 s |
| Mid-size detail | 0.82 / 0.59 / 0.30 | 0.90 / 0.77 / 0.46 | 0.42 at 1 s, 0.02 at 2 s |

- Over the 20 s patch alone, big shapes are 0.98 / 0.94 at 1 / 2 s, the reference's values.
- Mid-size detail holds a little longer than the reference's: 0.77 against 0.59 at 1 s. It errs towards calm, so I left the fibre life as it was.
- The fast brightness swing is 0.59 (step 5: 0.66). The flash settings are unchanged; the swing differs because the shape under the flashes differs.

**By eye:**
- `out/patches/v3/v3_reference_every2_vs_step6_every3_frames_187.5-197.5.jpg`: the reference every 2nd frame above, step 6 every 3rd frame across 10 s below. It reads as one held shape that flashes.
- `out/patches/v3/v3_reference_vs_step5_vs_step6_sheet.jpg`: step 5 changes arrangement from second to second; step 6 is the same crossing ribbons slowly bending.

**V1 and V4 proofs** (with the step 6 code):
- V1: switch on = C and switch off = A on 300/300 frames (`out/phase2/v4/checks/v1_reproof_step6.txt`).
- V4: bass layer off = r04 on 600/600 frames (`out/phase2/v4/checks/r04_proof_step6.txt`).
- Both pass in both orientations.

### Files

- `out/patches/v3/v3_167.5-187.5_{9x16,16x9}.mp4` and `v3_calmer_167.5-187.5_{9x16,16x9}.mp4`, with the same names as before; step 5's are in `out/patches/v3/superseded_step5/`.
- `out/patches/v3/v3_whole_section_167.5-211.5_{9x16,16x9}.mp4`: V3 alone, without the crossovers into V2 before it and V4 after it.
- The full song was not re-rendered or re-joined.
- Snapshot: `snapshots/20261204_1403_step6_V3_still`.

### Still off (from step 5, unchanged by this step)

- Loose fibre fragments around the ribbons.
- Ribbons narrower than V3's two broad sheets, running more vertically (S-curves) than V3's diagonal.
- The flashes are shallower than the reference's white blow-outs.

### Open choices (settings)

- `evolve_offset`: which shapes the section shows. -11 gives broad crossing ribbons; -33 is closer to the reference's layout (a diagonal band low in the frame with a dark top) but has more loose fibres.
- `evolve_speed` (0.04): how far the shape travels over the section.

## Update 2026-12-04 15:14 IST: step 9, V3 back to the overnight speed, without the sudden shifts

Brief: `briefs/step9_v3_overnight_speed.md`. **The user's choice:** "lets just go with the overnight speed on v3". Step 6 had made V3 too still for them. This is the overnight V3 with the chord re-arrangements off and nothing else changed.

### What changed (`viz/timeline.toml`, V3 only)

| Setting | Step 6 | Step 9 |
|---|---|---|
| `[looks.v3.flame] evolve_speed` | 0.04 | 0.3, the overnight value |
| `[looks.v3.flame] evolve_offset` | -11.0 | 30.8947, which starts the section on the overnight V3's own starting shape (its phase at 167.5 s was 72.7697) |

- `chord_kick` stays 0.0 and `drift` stays 0.25.
- I diffed the V3 settings against the reviewer's `out/review_tests/v3_speed_2026-12-04/1_original_speed_no_shifts.toml`: these two values were the only differences.
- Nothing from the rejected cloth-wave test is in `viz/`.

### Checks

- **V3 proof**, now `viz/dev/v3_proof.sh`, which replaces the step 6 proof from now on:
  - 167.5–187.5 s at 720p from `viz/`;
  - identical to `out/review_tests/v3_speed_2026-12-04/1_original_speed_no_shifts_{9x16,16x9}.mp4` on 600/600 frames in both orientations (`out/phase2/v3/step9_proof/proof.txt`).
- **`shift_check.py`** at 1080p (`out/phase2/v3/step9_shift_check.txt`):

| Clip | Shifts (next-frame change above 0.05) | Largest next-frame change |
|---|---|---|
| Whole section, both orientations | 0 in 44 s | 0.0435 |
| Main patch | 0 in 20 s | 0.0435 |
| Calmer patch | 0 in 20 s | 0.0218 |

- **V1 and V4 proofs** pass in both orientations:
  - V1: switch on = C and off = A on 300/300 frames (`out/phase2/v4/checks/v1_reproof_step9.txt`);
  - V4: bass off = r04 on 600/600 frames (`out/phase2/v4/checks/r04_proof_step9.txt`).

### Files

- `out/patches/v3/v3_167.5-187.5_*`, `v3_calmer_167.5-187.5_*` (`drive.flash` 3.0) and `v3_whole_section_167.5-211.5_*`, all at 1080p with sound, with the same names as before.
- The step 6 files are in `out/patches/v3/superseded_step6/`.
- The full song was not touched.
- Snapshot: `snapshots/20261204_1512_step9_V3_overnight_speed`.
