# Phase 2d report: the V2 look (bokeh behind bars), overnight step 2

**Written:** 2026-12-04 05:32 IST · **Builder session** · Brief: `briefs/overnight_step2_v3_v2.md` (V2 part). Time box about 45 minutes, used. As the brief allowed, I kept a rough result.

## Status

V2 is built as its own look, `[looks.v2.*]`, with a new glitter generator (`shaders/glitter.vert`, `params.Scenes`).
- **What works:**
  - The breakdown's arc reads. It starts as a few sharp specks on black, then fills, brightens and softens as the filter opens.
  - A new scene comes on each bar line, with its own layout (dark bars in front, an open field, or mirrored top to bottom), flake placement and colour.
  - Flakes churn after each cut and settle in place, twinkle while they hold, and nothing travels across the frame.
  - Exposure flutters on the pulses, with the bass layer adding weight.
- **Still off:** it reads as an even field of bokeh particles; V2 looks like photographed macro glitter (big soft blooms, blown-out highlights, textured squiggles), and ours is the more computer-made of the two. The bars read only in some scenes. The flutter is not as deep as V2's.
- **Patches**, 127.5–167.5 s with sound, 1080p, both orientations, in `out/patches/v2/`:
  - `v2_127.5-167.5_{16x9,9x16}.mp4`, the main patch: cold scene colours only;
  - `v2_warm_127.5-167.5_{16x9,9x16}.mp4`, palette only: the reference's own colour sequence, warm scenes included;
  - the sheet beside them, `v2_reference_vs_r01_vs_r02_sheet.jpg`.

## What I built

- **Glitter generator** (`glitter.vert`):
  - A fixed number of flakes (`flakes` 6000), the same at every quality tier; more points only fill the flakes in. This keeps the live window and the final render showing the same picture.
  - Each flake is in focus as a tiny irregular squiggle (`squiggle` 0.006) or out of focus as a soft disc whose light spreads as it grows. Its depth is random, and the largest defocus radius follows the filter sweep (`blur_min` 0.002 + `blur_amount` 0.08 × `brightness_slow`).
  - The share of lit flakes also follows the sweep (`fill_min` 0.02 rising to all).
  - 60% of flakes gather in 6 clusters per scene (`cluster`, `clusters`, `cluster_size`); the rest are scattered.
  - Flakes twinkle as if turning to the light (`twinkle` 0.8). After each cut they jump and settle (`churn` 0.05, `settle` 0.5 s).
  - Dark bars and an optional horizontal band in front multiply the light (`bar_dark` 0.9; `band_dark` 0, so the band is off).
- **Scenes** (`params.Scenes`, `[looks.v2.scenes]`):
  - One scene per `bars_per_scene` bars (default 1, one bar = 1.818 s) from `start` 127.5, with hard cuts.
  - Layout weights: bars 1, open 1, mirror 0.6.
  - Bar placement (2–5 bars, half widths 0.02–0.09) and one colour per scene from `colors`, a list of palette positions cycled by scene.
- **Colour:** `palettes/v2_all.json`, sampled from all of V2.
  - Main patch: the cold end only (blue, violet-magenta, magenta; positions 0.0–0.12). V2's sampled palette has no teal, so teal is absent.
  - Warm patch: V2's own sequence, scene by scene: violet-magenta ×3, red-orange ×5, yellow-olive ×9, green, blue, violet-magenta ×3.
- **Light:**
  - Exposure follows the filter sweep (`level_curve = "brightness_slow"`, floor 0.02).
  - The exposure flash is on every pulse (`flash` 8.0) and the bass layer is on (`light` 1.5, no swell).
  - The bloom is strong (0.6 / 0.9 / 1.2) for the soft blooms.
  - Streaks are off: with streaks on, every speck got a four-point star.
- **Smoothing curve added:** `brightness_slow` (the song's brightness, attack 0.5 s, release 1.0 s).

## How I worked

**Survey** (`out/phase2/v2/survey/`):
- Four stills (`base_4.jpg`): tens of thousands of tiny evenly lit flakes everywhere, which read as TV static. I fixed the flake count and enlarged the discs.
- `survey_01`: the arc from specks to bokeh works, but every speck carries a star glint.

**Rounds** (`out/phase2/v2/rounds/r01`, `r02`; 127.5–167.5 s at 720p, both orientations; landscape three-column sheets V2 | best earlier | new, every 2 s, plus 12-frame runs across a cut):

| Round | What I saw |
|---|---|
| r01 | Clusters help. Specks still wear stars, the bars barely read, the flutter is weak, and flakes are too still within a scene. |
| r02 (chosen) | Streaks off, twinkle, stronger bloom, deeper flash, more churn. No stars, and the bars read in bar scenes. Still an even bokeh field rather than V2's macro footage. |

**Guard rails** (r02, every frame, 16:9):

| | V2 | Ours |
|---|---|---|
| Mid-size detail left after 0.1 / 0.2 / 0.5 / 1 s | 0.76 / 0.55 / 0.21 / 0.05 | 0.67 / 0.51 / 0.36 / 0.05 |
| Big shapes left after 0.5 / 1 / 2 s | 0.71 / 0.42 / 0.27 | 0.87 / 0.42 / 0.10 |
| Brightness variation | 0.63 | 0.55 |
| Fast swing | 0.71 | 0.57 |

## What still differs from V2, ranked

1. **Material.** V2 is photographic: big out-of-focus blooms, blown-out highlights, irregular glittering shards. Ours is a clean field of discs and specks.
2. **Bars.** V2's bars are bold dark columns over a bright, bloomed background. Ours read only where enough flakes sit behind them.
3. **Flutter depth.** 0.57 against 0.71. Early on, V2 goes fully black between pulses; ours does not quite.
4. **Breakdown start.** The first second (127.5–128.5 s) is bright and full, because the song's brightness is still high from the noise burst before it. After that the specks-on-black opening plays as intended.
5. **Cuts.** Hard cuts only; V2 also has some 4-frame dissolves and an occasional long hold.

## What did not work

- Point-count flakes: they read as TV static, and the picture changed with the quality tier.
- Lens streaks on specks: four-point stars that look computer-made.

## Open choices (settings)

- `bars_per_scene` (1).
- Layout weights (`layouts`).
- The colour lists (cold main, warm alternative).
- Flash depth (8.0).
- Bass layer on V2 (`light` 1.5).
- `twinkle` and `churn`.
- `band_dark` (0, band off).

## Update 2026-12-04 07:12 IST: step 5 improvement round (kept: closer by eye)

Brief: `briefs/overnight_step5_v3_v2_improve.md`. Time box about 30 minutes, used. **Result: closer to V2 than the step 2 state, so it is kept.** The colour item is only partly met.

### What changed, by the brief's ranking

1. **Four-point stars: found and removed.** They came from the lens hatch (the user's cross-hatched texture): its short cross arms on every isolated speck read as stars. The hatch is off for V2 (`lens.hatch.amount` 0). Streaks were already off.
2. **Uneven field:**
   - disc size is heavy-tailed (`blur_pow` 2.5: most small, a few large);
   - 3% of flakes are very large, soft blooms (`bloom_share`, `bloom_scale` 4, gaussian edge);
   - brightness spread is wider (`bright_spread` 2.2);
   - flakes gather in fewer, tighter places (`cluster` 0.85, `clusters` 4), which leaves empty dark areas.
3. **Bars:** in bar scenes a quarter of the flakes become a faint bright veil (`veil` 0.25, `veil_size` 0.2) behind the bars, so the bars read as bold dark columns. The bars are fully dark (`bar_dark` 1.0) and wider (half widths 0.04–0.12).
4. **Colour:** `vibrancy` 2.5, and scene colours at distinct palette positions for blue (0.0), blue-violet (0.016), violet (0.031), purple (0.047) and magenta (0.11–0.14). V2's sampled palette is pale (saturation 0.2–0.4), so the extra vibrancy is what separates them.
5. **Flutter:** `flash` 16 (was 8), `level_floor` 0, `exposure` 0.045. Early scenes go dark between pulses. Fast swing is 0.65 (step 2: 0.57; V2: 0.71).

### By eye

Sheet: `out/patches/v2/v2_reference_vs_step2_vs_step5_sheet.jpg` (V2 | step 2 r02 | step 5).
- **Closer:** no stars; an uneven field with big soft blooms and empty areas; bold dark bars over a bright veil in bar scenes; deeper flutter.
- **Still off:**
  - **Colour:** most scenes still read magenta-pink, and the blue scenes read grey-blue. They do not yet read as clearly blue, violet and magenta.
  - Clustered in-focus specks show as fine dotted patches.
  - It still reads as rendered glitter rather than V2's photographed macro footage.

### Guard rails (s5_r2, 720p)

| | V2 | Step 5 |
|---|---|---|
| Mid-size detail left after 0.1 / 0.2 / 0.5 / 1 s | 0.76 / 0.55 / 0.21 / 0.05 | 0.70 / 0.57 / 0.46 / 0.06 |
| Fast swing | 0.71 | 0.65 |

### Rounds

| Round | What I saw |
|---|---|
| s5_r1 | Stars gone, uneven field, bars bold. Large blooms showed as dotted rings, and pink washes. |
| s5_r2 (kept) | Gaussian edges on blooms and veil; darker base, deeper flash. |

### Files

- New patches: `out/patches/v2/v2_127.5-167.5_*.mp4` and `v2_warm_127.5-167.5_*.mp4`.
- The step-4 patches (step 2 look with the opening fix) moved to `out/patches/v2/superseded_step2/`.
- The breakdown chunk was re-rendered into `out/full/chunks_1080p_v2/`.

## Update 2026-12-04 14:36 IST: step 7, V2 rebuilt as a rigid crystal material (kept)

Brief: `briefs/step7_v2_crystal.md`. Time box about 75 minutes, used. **Result: the jelly is gone.** Inside a scene every piece stays where it is; only the view (eased after the cut, never overshooting) and the light change. **What is still off** is the material's density and brightness: ours is darker and sparser than the reference, which is often filled edge to edge with bright material. The full list is below.

### What I built: a new generator, `crystal`

`viz/shaders/crystal.vert` and `crystal.frag`, plus `params.Crystal`. It replaces `glitter`; `glitter.vert` was removed from `viz/shaders`, and it is kept in the snapshots.

1. **A rigid field in depth, one view per scene.**
   - A scene lays out its pieces once, from the scene number. Each piece has a screen anchor and a depth between 0.35 and 4 (the focal plane is at 1).
   - Most pieces belong to aggregates, like broken crystal: 20 elongated clumps per scene, each at one depth, with its fragments sharing a grain direction. Others sit on a tilted material surface, which is sharp where it crosses focus.
   - The camera is one offset per scene, a function of the scene's age only: `dir × (settle × (1 − e^(−age/0.3 s)) + travel × age)`.
     - Most scenes ease 0.01–0.04 frame heights to rest.
     - 20% travel at 0.05–0.17 frame heights per second, the reference's rates.
     - Near pieces pass faster than far ones (offset / depth).
     - The movement is monotone: no spring, overshoot or oscillation.
   - The per-flake churn is gone entirely.
   - The fill and the softness are held for the whole scene from its start. They follow the slow filter sweep from scene to scene, never within a scene and never on the pulses.
2. **Glints from facets.** Each piece has its own facing, a point in a disc. It lights when a light's direction is within `glint_width` of it.
   - **The lights:** a slow drift, and a new direction on every pulse for the last three pulses. Each pulse's glint rises in about a frame and dies over a few (attack 0.02 s, decay 0.1 s).
   - **After a cut:** a new light direction on every frame, at full strength for 0.6 s and then fading out over 1.2 s. This carries the burst; the pieces never move.
3. **Shards, not dots.**
   - **In focus:** each piece is a random elongated triangle (50% are needles or scratches), with its own angle and a lognormal length.
   - **Out of focus:** gaussian sprites whose size comes from the piece's depth.
   - **Sprite mechanics:** the sprite size is capped at the GPU's 64 px point size. A larger blur spreads the sprites instead, so the live window and the final render match.
   - **Fixed sample set:** 12000 pieces × 80 samples per scene, the same at every quality tier. The engine draws no more than that set (`Engine.budget`).
4. **Lattice and streaks.**
   - Lattice scenes (half of them) have 1–6 wide or narrow dark bars and a horizontal band with thin lines beside it. They are fixed to the frame for the whole scene, dark (0.9) and soft-edged.
   - Still vertical streaks sit on the glass, fixed to the frame, in 60% of scenes.
   - The speckle-fog veil is removed.
5. **Glare:** soft sprites gathered at one side of the frame (the side is set per scene). They light only on the brightest pulse frames (flash above 0.5).

**Kept as briefed:**
- cold colours only;
- one scene per bar;
- the opening on a few sharp specks at 127.5 s (scene 0 holds `fill_min`);
- the exposure flutter on the pulses (`flash` 4);
- the bass layer;
- no star glints (hatch and streaks off).

The mirror layout is dropped; the brief does not list it.

### Checks

**By eye** (sheets at 480 px per frame, the reference above ours, in `out/patches/v2/`):

| Sheet | What it shows |
|---|---|
| `v2_first_4s_every_frame_reference_vs_step7.jpg` | Every frame of the first 4 s. No piece moves on its own and nothing swells. Glints come and go from frame to frame; the specks stay put. |
| `v2_after_cut_12_frames_reference_vs_step7.jpg` | The first 12 frames after a cut. A different set of lit facets in each frame, while the pieces stay put. The view eases slightly, with no overshoot. |
| `v2_settled_8_frames_reference_vs_step7.jpg` | 8 frames late in a scene. Same pieces in the same places, light changing. |
| `v2_reference_vs_step5_vs_step7_sheet.jpg` | One frame every 2.5 s. It reads as macro material (sharp clumps, soft masses, bokeh, lattices), not as an even particle field. |

**Guard rails** (1080p, 16:9, every frame; `out/phase2/v2/step7/coarse_step7_1080p_16x9.txt`):

| | V2 reference | Step 7 |
|---|---|---|
| Next frame keeps the same pieces once settled (mid-size similarity, scene age ≥ 1.4 s) | 89–95% | median 0.94 (10th percentile 0.84) |
| Mid-size detail still the same after 0.1 / 0.2 / 0.5 s | 0.76 / 0.55 / 0.21 | 0.65 / 0.61 / 0.45 |
| Fast brightness swing | 0.71 | 0.61 |
| Brightness variation | 0.63 | 0.53 |

**Proofs** with the step 7 code, all frame-identical in both orientations:
- V1: switch on = C and off = A on 300/300 frames (`out/phase2/v4/checks/v1_reproof_step7.txt`).
- V4: bass off = r04 on 600/600 frames (`out/phase2/v4/checks/r04_proof_step7.txt`).
- V3: identical to step 6 on 1320/1320 frames, calmer variant, whole section at 720p (`out/phase2/v3/step7_check/proof.txt`).

### Rounds (`out/phase2/v2/step7/`, `out/phase2/v2/rounds/s7_r1`–`s7_r4`)

| Round | What I saw |
|---|---|
| c01 | Works, but 360 streaks per scene as dotted lines, and the material far too dark. |
| c02 / s7_r1 | Rigid at last. But an even scatter of separate round blobs: the user's "colloidal" again. |
| c03 / s7_r2 | Aggregates (clumps at one depth, shared grain): clumps and soft masses appear. Most pieces still medium-soft round dots. |
| c04 / s7_r3 | Wider aperture (`blur_amount` 0.12), more pieces near focus, glints stronger than diffuse light: sharp needle clumps, soft masses, bokeh. Reads as material. |
| s7_r4 (kept, flash 4) | Whole section. Fast swing brought down from 1.2 to about 0.6. |

### What is still off, ranked

1. **Density and brightness.** The reference is often filled edge to edge with bright material and glare (10 s, 16 s, 33.5 s). Ours is darker and sparser, especially late in a scene, when the burst glints have faded and the diffuse light (0.15) is low.
2. **Blobs.** Out-of-focus pieces are round gaussian discs, so some scenes still read partly as bokeh dots. The reference's soft blobs are irregular.
3. **Glints.** A glint lights the whole shard. The reference glints at points and edges. A large out-of-focus glinting needle reads as a smooth bright capsule.
4. **Colour.** It reads pale lavender and grey-blue rather than clear blue, violet and magenta. The cold palette positions are pale, and glints mix towards white. The opening scene is grey-white, where the reference's is magenta-violet.
5. **Streaks:** too faint to read in most scenes.
6. **The burst never settles.** It lasts 0.6 + 1.2 s, which is the whole 1.818 s scene, so a scene never fully calms.

### Open choices (settings, `[looks.v2.crystal]` and `[looks.v2.scenes]`)

- `diffuse` and `light.exposure`: how much material shows without a glint (item 1 above).
- `glint_pulse`, `glint_burst`, `glint_width`: how much sparkle, and how many pieces light per light.
- `blur_amount`: how soft the out-of-focus layers are.
- `burst`: its length and calming.
- `travel`, `travel_speed`: how many scenes move, and how fast.
- `layouts`: the share of lattice scenes.
- `streaks`: how many streaks.
- `glare_gain`, `glare_threshold`.
- `colors`: the cold sequence.

## Update 2026-12-04 15:01 IST: step 8, V2 busier and no scene template (kept)

Brief: `briefs/step8_v2_busier_not_templated.md`. Time box about 60 minutes, used. Only the user's two points were worked on; the step 7 "still off" list was left alone, as the brief says.

### Point 1: no template

| What | Step 7 | Step 8 |
|---|---|---|
| View inside a scene | eased offset after each cut (`settle`, `travel`) | removed: the view does not move inside a scene |
| Scene lengths | all 1.818 s | irregular, every cut on a song pulse |
| After a cut | a new light direction every frame, fading over 1.8 s (a per-scene light envelope) | a burst of different whole views, then the scene's view lands and holds |
| Glints | every pulse lit about the same number of pieces | each pulse lights a different number of pieces, and how strongly follows the pulse |

**Scene lengths.** A seeded schedule (`params.Crystal.schedule`, `[looks.v2.scenes]`) draws each scene's kind:
- about a bar (×0.85–1.2), weight 0.7;
- a half bar, 0.12;
- a long hold of 2–4 bars, 0.1;
- a run of 2–4 quick cuts of 0.25–0.6 s, 0.08.

Each cut moves to the nearest song pulse, and no scene is shorter than 0.25 s. After a short kind comes a bar or a long hold, so short cuts never pile up. The schedule is redrawn until the first 40 s hold at least two long holds.

The 24 scenes in 127.5–167.5 s, in seconds: 1.05 1.84 0.72 0.42 0.75 1.97 0.59 0.92 0.32 0.64 1.65 1.80 1.37 2.17 0.26 0.30 0.39 2.06 2.02 7.50 0.89 2.10 7.28 1.56.

**Bursts.** Every view, including each burst view, is its own rigid layout of the material, so no piece ever moves alone:
- 25% of cuts have no burst; the rest last 0.1–0.6 s, drawn per cut;
- a new whole view comes every 1 or 2 frames (drawn per cut), each at a brightness of ×0.4–1.6, so bright and dark frames mix;
- the lattice, the streaks on the glass and the glare stay put through the burst.

The 24 cuts' bursts, in seconds: 0.24 0.40 0.32 0.21 0 0 0.37 0.59 0.51 0.59 0.59 0.38 0.32 0.11 0.43 0.50 0.29 0.49 0.21 0 0.50 0 0 0.

**No light envelope per scene.** The per-frame burst light and its fade are removed.
- Brightness now follows only the music: the pulses' flash, the bass layer, and the filter sweep through the level curve.
- Each pulse's glint width is ×0.5–1.6 (`glint_vary`), so the number of pieces it lights varies, and its strength follows the pulse's strength.

### Point 2: busier

- **Fine grit** (`grit` 0.5, `grit_length` 0.003, `grit_depth` 0.05): half of the pieces are tiny sharp specks close to the focal plane, in the clumps and between them.
- **More pieces:** `pieces` 24000, up from 12000.
- **Fuller opening:** `fill_min` 0.3 (was 0.02). The opening scene has texture instead of a dozen specks and stays the dimmest.
- **Less blur, not more:** `blur_amount` 0.07 (was 0.12), so later scenes keep their sharp detail instead of going soft.

### Checks

**`v2_template_check.py`** on the 1080p 16:9 patch, with the real scene starts (`out/phase2/v2/step8_template_check_1080p_16x9.txt`):
- Slide speed is 0.000 (90th percentile at most 0.001) at every time since the cut from 0.4 s on. The only movement is in the first 0.4 s, where it reaches 2.7–2.9 short-sides/s at the 90th percentile: those are the bursts' whole-view changes. The one 0.945 at 2.0–2.2 s is the frame pair across the next cut, which ends a 2.17 s scene.
- Brightness relative to the scene mean has no shape that falls the same way in every scene. The medians go 1.08, 0.89, 0.88, 0.90, 1.02, 0.94, 0.89, 1.08, 0.98 … with wide bands (about 0.7–1.4) in every row. Step 7 fell from 1.12 to 0.76 in every scene.

**By eye** (480 px per frame):
- `out/patches/v2/v2_three_cuts_16_frames_step8.jpg`: the 16 frames after three cuts, side by side.
  - Cut at 1.05 s: 12 frames of different whole views, bright and dark mixed, then it holds.
  - Cut at 4.02 s: no burst; held from the first frame.
  - Cut at 7.33 s: about 0.6 s of views changing every second frame, then it holds.
- `out/patches/v2/v2_settled_8_frames_step7_second_scene_vs_three_step8_scenes.jpg`: step 7's second scene beside settled frames from three step 8 scenes (2.89, 21.23 and 31.72 s). All three are denser in small sharp pieces and fine texture than step 7's second scene.

**Other measures** (`coarse_check.py`, 1080p 16:9; `out/phase2/v2/step8_coarse_1080p_16x9.txt`):

| | V2 reference | Step 8 |
|---|---|---|
| Fast swing | 0.71 | 0.61 |
| Brightness variation | 0.63 | 0.35 |
| Mid-size detail still the same after 0.1 / 0.2 s | 0.76 / 0.55 | 0.97 / 0.88 |

Inside a scene ours holds its detail more than the reference does: the glints change less of the picture than the reference's do.

**Proofs** with the step 8 code, frame-identical in both orientations:
- V1: switch on = C and off = A on 300/300 frames (`out/phase2/v4/checks/v1_reproof_step8.txt`).
- V4: bass off = r04 on 600/600 frames (`out/phase2/v4/checks/r04_proof_step8.txt`).
- V3: identical to step 6 on 1320/1320 frames (`out/phase2/v3/step8_check/proof.txt`).

### Files

- `out/patches/v2/v2_127.5-167.5_{9x16,16x9}.mp4` and its settings file. The step 7 patch and its sheets are in `out/patches/v2/superseded_step7/`.
- The full song was not touched.
- Snapshot: `snapshots/20261204_1459_step8_V2_irregular_busier`.

### Still open (about the user's two points only)

- **The schedule is one seeded draw.** A different `seed` or `lengths` gives another arrangement. The first scene (1.05 s) and the two long holds (7.5 s at 148.7 s, 7.3 s at 159.2 s) fall where this draw put them; neither long hold is in the first 20 s.
- **Glints vary less than the reference's within a scene:** mid-size detail after 0.2 s is 0.88 against 0.55. If the settled scenes look too still, `glint_pulse` and `glint_vary` are the settings.
- **The grit is even-textured.** Busier, but it could read as fine sand in the open scenes.

### Open choices (settings)

- `[looks.v2.scenes]`: `lengths`, `long_bars`, `quick`, `quick_run`, `long_holds`, `burst_none`, `burst_length`, `burst_step`, `burst_gain`.
- `[looks.v2.crystal]`: `grit`, `grit_length`, `pieces`, `fill_min`, `blur_amount`, `glint_vary`.

## Update 2026-12-04 16:06 IST: step 10, the V2 the user accepted is now in `viz/`

Brief: `briefs/step10_v2_accepted_camera.md`.
- The user rejected step 8.
- The accepted V2 is the reviewer's clip 1, `out/review_tests/v2_camera_2026-12-04/1_slower_wandering_path_{16x9,9x16}.mp4`. It is step 7's crystal model plus the reviewer's changes.
- **Result:** `viz/` renders it frame for frame. The render is even byte-identical to the accepted files.

### What changed in `viz/`

- **`viz/engine.py` and `viz/shaders/crystal.vert`** are back to step 7 (`snapshots/20261204_1432_step7_V2_crystal`). `crystal.frag` had not changed.
- **All of step 8's V2 work is gone:** the view bursts (`uView` and its schedule), the grit, the quick kind, the per-pulse glint width, and their settings.
- **`viz/params.py`** is the reviewer's `params_with_changes.py`. I checked that file against their diff (`params_changes_against_step7.diff`) and they match. On top of it, three changes that leave the frames unchanged:
  1. The `step_frames` mechanism and its key are deleted. The user chose the version where it is `[1, 1]`, so it did nothing.
  2. The `Crystal` docstring now describes the accepted model, and the redundant `i = k` alias is gone.
  3. Before the first scene (V2 shown alone, before 127.5 s, in the live window) the camera's age is held at 0. Without this, the travel's step count went negative and the frame failed. Inside the section the age is never negative, so nothing changes there.
- **`viz/timeline.toml`:**
  - The `[looks.v2.*]` tables are the reviewer's `1_slower_wandering_path.toml` without `step_frames`.
  - V3 stays as step 9 (`evolve_speed` 0.3, `evolve_offset` 30.8947).
  - V1 and V4 are unchanged. Apart from V3 and the active look, those tables were identical to the reviewer's file.

**What the accepted V2 is, compared with step 7** (the reviewer's changes):
1. Scene lengths are uneven and cut on the song's pulses (`schedule()`: about a bar, a half bar, or a long hold).
2. Every scene has its own camera move and none comes to rest: its own ease out of the cut into a travel at its own speed.
3. The travel's heading wanders and its pace rises and falls (`turn`, `pace`, `wander_rate`). Only the fast scenes are slowed (`travel_soften`, `settle_soften`).
4. The light after a cut differs per cut, and half the cuts have none.
5. `fill_min` is 0.10.

### Proofs, all frame-identical in both orientations

- **V2:** `viz/dev/v2_proof.sh` (new) renders 127.5–167.5 s at 1080p. It equals the accepted clip on 1200/1200 frames (`out/phase2/v2/step10_proof.txt`). This is V2's proof from now on.
- **V1:** switch on = C and off = A on 300/300 frames (`out/phase2/v4/checks/v1_reproof_step10.txt`).
- **V3:** `viz/dev/v3_proof.sh`, 600/600 frames (`out/phase2/v3/step10_proof.txt`).
- **V4:** bass off = r04 on 600/600 frames (`out/phase2/v4/checks/r04_proof_step10.txt`).

### Files

- `out/patches/v2/v2_127.5-167.5_{9x16,16x9}.mp4` and `v2_127.5-167.5.toml` are the proven render.
- The step 8 patch and its sheets are in `out/patches/v2/superseded_step8/`. README updated.
- The full song was not touched.
- Snapshot: `snapshots/20261204_1604_step10_V2_accepted_camera`.
