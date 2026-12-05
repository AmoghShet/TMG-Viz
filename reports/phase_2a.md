# Phase 2a report: the V1 look

**Written:** 2026-12-04 02:20 IST (supersedes the 01:45 version) · **Updated:** 2026-12-04 03:58 IST (V1 = C with an on/off switch; see "To watch V1 live"), 03:47 IST (baseline A adopted, option C; see the first section), 03:06 IST (look fix round, 30 fps default; superseded by A) and 02:40 IST (pulse list, every-frame study, 30/60 fps) · **Builder session** · Spec: the reviewer's Phase 2a brief plus its follow-up (user feedback and frame-by-frame motion measurements, `refs/motion_study/`), `PLAN.md` §3, §6, §10, §11.

## Update 2026-12-04 03:47 IST: V1 baseline = A (haze only); option C (centre flare on pulses)

Brief: reviewer's restart message after the user picked "A, haze only" (NOTES 03:26). The round-15 restore is withdrawn and was not started. Only a snapshot had been made.

### Step 1: A adopted exactly

- `viz/timeline.toml` now equals `out/review_tests/haze_2026-12-04/A_haze_only.toml` in every value. The eight changes, all inside `looks.v1`:
  - `flame.evolve_speed` 0.9, `flame.evolve_amount` 1.0, `flame.flow_evolve` 0.5;
  - `light.exposure` 0.1, `light.hot_warmth` 0.0, `light.vibrancy` 1.3;
  - `drive.flash` 2.5;
  - bloom gains [0.4, 0.7, 0.9].
- Only the comments beside `hot_warmth` and `vibrancy` differ from A's file, and only in wording.
- Snapshots:
  - `snapshots/20261204_0311_fixround_final` (before);
  - `snapshots/20261204_0327_A_baseline` (A adopted);
  - `snapshots/20261204_0347_A_baseline_with_C_option_off` (current code, with C's settings file beside it).

### Step 2: proof that it matches A

- I rendered 44–54 s at 1080p in both orientations: `out/phase2/v1/clip_44.000_54.000_1080p_{9x16,16x9}.mp4`.
- I compared every decoded frame by checksum (`ffmpeg -f framemd5`) against `A_haze_only_{9x16,16x9}.mp4`:
  - all 300 of 300 frames are identical in both orientations;
  - the audio is identical (md5);
  - the files differ in one byte of the container. Nothing in the picture or sound differs.
- The fix-round clips and contact sheets are moved to `out/phase2/v1/superseded_0306_fixround/`. Nothing is deleted.
- coarse_check on the adopted clip reproduces your A numbers:

| | A adopted | V1 |
|---|---|---|
| Mid-size detail still the same after 0.2 s | 0.43 | 0.39 |
| Fast brightness swing | 0.39 | 0.29 |

### Step 3: option C, A plus a centre flare on pulses (separate; not in the baseline)

**Files** in `out/review_tests/haze_2026-12-04/`:
- `C_haze_with_centre_flare.toml`: A plus two values, `drive.centre_gain` 3.0 and `drive.centre_matter` 2.0;
- `C_haze_with_centre_flare_{9x16,16x9}.mp4`;
- review sheet `C_haze_with_centre_flare_vs_A_vs_V1.jpg`;
- all six tries in `C_check/` (each try has its settings, clips, shape and coarse output, and centre crops).

**How it works** (new settings in `[looks.v1.drive]`; both gains are 0 in the baseline):
- **Timing:** the flare fires on a share of pulses (`centre_rate` 0.7, chosen with a separate seed so arm flares are unchanged). It rises in about a frame and dies over a few (`centre_attack` 0.015 s, `centre_decay` 0.1 s), on the same pulse list as the arm flares.
- **Cross:** the invisible core source that feeds the streak arms rises ×(1 + `centre_gain`), so the cross flashes from the crossing.
- **Matter:**
  - Near the crossing (`centre_reach` 0.1 frame heights), the matter is multiplied by 1 + `centre_matter` × (density / `centre_level`)^`centre_pow`, with level 15× the frame mean and pow 2.
  - Nothing is drawn. Where there is no matter, nothing is added.
  - The steep density curve lifts only the densest parts, so the flare takes the matter's shape and the haze is barely touched.
- **Code:** a `pick` argument on `Pulses.curve`, `Drive.centre`, the core-gain multiplier in `Params.at`, the matter term in `resolve.frag`, and the uniforms in `engine.py`.

**A is unchanged by this code:**
- A 47.5 s still rendered with the code from before C and with the current code is byte-identical (float frame and both PNGs).
- The full 44–54 s clip re-rendered with the current code matches the A clip on all 300 decoded frames in both orientations (`C_check/baseline_proof.txt`).
- Stateless re-checked with the current code: two processes give byte-identical output, and refine equals the final tier (`C_check/final_log.txt`).
- The live window runs.

**By eye, on the three-column sheet** (V1 | A | C; every 0.2 s from 2.0 s, plus 12 consecutive frames across two of our pulses, frames 160–171):
- **Between flares C is identical to A.** Most of the 0.2 s samples fall between flares, because a flare lasts about 3 frames.
- **First flare (frames 162–164):** a white hot spot at the crossing with a short cross. It is up by frame 163 and gone by 165.
- **Second flare (frames 166–168):** an irregular white-blue blowout along a fold just right of the crossing. It is not round, and is gone within about 3 frames.
- **The strongest flare (frame 293, in the centre crops):** a large white burst with broad cross bands. The streak pass smears the big bright area into wide bands, and this one can read as a star.
- **Against V1:**
  - V1's flares cover more area and last longer: its centre glows pink-white for many frames in its run (frames 34–45).
  - V1's flares are warm, while ours are white to blue-white, because the haze under them is violet and blue.
- In none of the frames I looked at does it read as a drawn ball.

**What did not work** (`C_check/try1`–`try4`):
- try1, brightening the matter in a round weight around the crossing, made a soft white ball. A's centre matter is smooth haze, so a round weight shows its own round shape.
- try2, the core source alone, gave only a thin white cross, with no matter in it.
- try3, a weight shaped along the axes, made a fat drawn-looking plus sign.
- try4, the steep density curve at too low a level, whited out the centre with broad cross bands. A's centre is 3–50× the frame's mean density, which I measured on the accumulation buffer.
- try5 and try6 use level 15 and pow 2. try6 has double try5's matter gain, and it is the one delivered as C.

**Guard rails** (every frame, 9:16):

| | A | C | V1 |
|---|---|---|---|
| Mid-size detail still the same after 0.2 s (coarse_check) | 0.43 | 0.42 | 0.39 |
| Fast brightness swing | 0.39 | 0.42 | 0.29 |
| Frames with no near-white at the centre | 72% | 36% | 57% |
| Near-white area, 95th percentile (V1 max 0.256) | 0.002 | 0.138 | 0.256 |
| Hue: violet / blue / pink / warm % | 67 / 21 / 12 / 0 | 67 / 21 / 12 / 0 | 63 / 11 / 22 / 3 |

- C has near-white in more frames than V1 but smaller in area. Part of C's count is the bright crossing point of the cross itself, which A also has in 28% of frames.
- Hue is unchanged by C.

### Still open (not touched, as instructed)

- No amber or warm in A or C (warm 0%).
- Pulses are 3.5–3.9 per second and irregular, against V1's regular 4.6.
- A and C have less visible structure than V1: haze rather than filaments along the axes.

These are for you and the user to decide; I changed none of them.

## Update 2026-12-04 03:06 IST: look fix round (core, arms, colour, smoke) and 30 fps default

This section supersedes the look numbers below. The motion still passes (frame-to-next similarity 0.936 / 0.806 against V1's 0.934 / 0.819).

### Status of the four issues

| Issue | Status | Evidence (every frame, `shape_check.py` and `study.py`, 44–54 s, 1080p, 30 fps, 9:16) |
|---|---|---|
| 1. Core: no permanent white disc | **Partly closed** | The drawn disc is gone: no near-white in 53% of frames (V1 57%), and brightness by distance from centre is 1.00 / 0.89 / 0.79 / 0.68 (V1 1.00 / 0.86 / 0.75 / 0.65; before 1.00 / 0.68 / 0.56 / 0.49). **But** dense smoke still collects into a round pinkish-white mass at 0.7–0.85 brightness in some stretches (46.8–47.6 s on the 48-frame sheet). A centre area above 0.7 is present in 95% of our frames against 66% of V1's. Core variation is 0.16 (V1 0.25). Core lag behind loudness is +33 ms (V1 +300 ms). |
| 2. Arms: thin, sharp, bluish-white, tapering | **Partly closed** | Thin and bluish-white (colour measured from V1's arms). Near the core the taper is on target: half strength by 0.06–0.13 short-sides (V1 0.07–0.14), a fifth by 0.34–0.43 (V1 0.37–0.48). The 9:16 view's up/down arms are too weak at their far end, 0.05–0.06 (V1 0.08–0.10); left/right arms are 0.17–0.18 (V1 0.15–0.24). By eye the cross is much fainter than V1's at sheet size. Flare timing is kept: absent 18–27% (V1 20–34%), variation 0.74–0.79. |
| 3. Colour zoned in the smoke | **Shares closed, change rate open** | Hue shares violet 61 / magenta-pink 26 / blue 7 / warm 6% (V1 63 / 22 / 11 / 3; before 96 / 3 / 0 / 0). Warm share per frame at the 95th percentile is 0.16 (V1 0.14), but the maximum is only 0.20 (V1 0.38). **Dominant-colour changes: 1.6 per second against V1's 11.** By eye our warm reads salmon-pink rather than V1's amber. |
| 4. Smoke structure | **Open** | Haze volumes (70% of points blurred) and the seam flow are in. The structure is still smooth ribbons and tubes: no fine wisps or sharp fold edges like V1's f0001. Fine structure left after 1 s / 2 s is 0.12 / 0.09 (V1 0.25 / 0.24; it was 0.21 / 0.22 with the old constant core disc). Steepest edges: 0.037 (V1 0.026). |

**Rounds:** r1–r10, two over the budget of about 8. After them I made one more change, a fix for a live-preview bug (below), so the final clip is a twelfth render. I stopped as asked.

### What changed (all values are named settings in `viz/timeline.toml`, `[looks.v1.*]`)

- **Core:**
  - The core no longer appears as its own picture element. It is an invisible light source (`light.core_gain` 10, `core_size` 0.0008) added only inside the streak pass (`streak_down.frag`), so it feeds the arms without drawing a disc.
  - The resolve pass no longer draws a core. The halo is off (`halo_gain` 0).
  - The hot spot is wherever the smoke is densest. Dense parts shift toward the palette's warm end (`light.hot_warmth` 0.8, `hot_level` 2.5), and `vibrancy` is 2.0.
  - The slow swell is exposure following `level_slow` (loudness smoothed at 0.3 s attack / 0.5 s release).
- **Arms:**
  - Streaks now fall off in two parts, a short part and a long tail: weight ∝ σ·((1−tail)·e^(−σ/length) + tail·e^(−σ/tail_length)). Settings: `lens.streak.tail` 0.12, `tail_length` 0.35, `h_length` / `v_length` 0.11, gains 15 / 12.
  - The arm colour is measured from V1's arms by `compare.py palette --cross` and stored in `palettes/v1.json` (`arm`). Streak light is pulled to it by `streak.tint` 1.0.
  - Flare timing is unchanged (`drive.*`).
- **Colour zones** (`flame.zone` 1.0, `zone_scale` 1.8, `zone_speed` 0.6, `zone_contrast` 1.0):
  - Each point takes its palette position from a noise field at its current place.
  - The field goes through a logistic fit of its own distribution, so positions spread evenly over the palette. I checked this with a numpy copy of the shader noise: mean 0.493, sd 0.140.
  - The per-pulse colour cast is off (`drive.tint` 0). It washed every zone to one colour.
- **Smoke:**
  - 70% of points are blurred into haze (`flame.haze_share` 0.7, `haze_min` / `haze_max` 0.02 / 0.06).
  - A larger, slower flow octave breaks up the even cell size (`flow_large` 1.0).
  - The flow mismatches across the master's vertical axis (`seam_flow` 1.0), which gives the 9:16 view's horizontal seam.
  - Soften is 0.0015, down from 0.0025. The hatch is unchanged (amount 1.2).
- **Bloom** is lower (gains 0.3 / 0.5 / 0.6), so the zones are not veiled.
- **30 fps is the default** (`[output] fps = 30`; `--fps` stays). Clips are delivered at 30 only. The 02:40 60 fps clips are moved to `out/phase2/v1/superseded_0240/`.
- **The live window renders one picture per video frame.** It is the same frame the export shows (sampled at the frame's middle) and is re-presented on the display refreshes in between. Pause-to-refine keys on the frame index. The benchmark's budget comes from the fps setting.
- **Live tier** is 1280×720 at 0.5 points per pixel (was 960×540).
  - Benchmark, 10 s from 0:44: frame median 18.7 ms, 95th percentile 21.5 ms; frames as live, 95th percentile 28.5 ms; 0% over 33.3 ms (`live_benchmark_30fps.txt`).
  - 1080p at 0.5 points per pixel is 44 ms, too slow. 720p at 1.0 is 29 ms but 20% of frames go over in the live loop.
- **Live-preview fix (`resolve.frag`):**
  - The bug: live was 16% brighter and pinker than final at the same moment. The hot-warmth test read each pixel's own point count, which is noisy at 0.5 points per pixel. Noise above the threshold turned into extra warm light. Switching hot warmth off brought live within 5% of final, which confirmed the cause.
  - The fix: the test now reads the neighbourhood density from the density-estimation pass. Live is now within 4% of final with matching hues. The final changed by −3% brightness.
- **Export:** 150 ms per 1080p frame.
- **Stateless (re-checked at 30 fps):** two separate renders of 61.25 s are byte-identical (`6728fd36…` 16:9, `aef7aa8e…` 9:16). Four live passes refine to exactly the final-tier frame at 1280×720 (`stateless_check.txt`).
- **Pulses:** 36 of 39 land within one frame, median +10 ms (`dev/pulse_timing.py`).

### Rounds (6 s, 44–50 s, 1080p, 30 fps; files `out/phase2/v1/study/rounds/rN_{shape,study}.txt`)

| Round | No near-white | Arms fall to a fifth by (up / down / left / right) | Violet / pink / blue / warm % | Core variation | Frame-to-next |
|---|---|---|---|---|---|
| r1 core invisible | 97% | 0.75 / 0.77 / – / – | 27 / 5 / 66 / 1 | 0.17 | 0.831 |
| r2 | 61% | 0.18 / 0.25 / 0.09 / 0.22 | 85 / 12 / 3 / 0 | 0.15 | 0.910 |
| r3 | 32% | 0.74 / 0.83 / – / – | 92 / 5 / 3 / 0 | 0.11 | 0.948 |
| r4 | 26% | 0.61 / 0.49 / – / 0.46 | 83 / 11 / 6 / 0 | 0.11 | 0.948 |
| r5 | 27% | 0.61 / 0.50 / – / 0.46 | 69 / 9 / 22 / 0 | 0.11 | 0.947 |
| r6 zones at current place | 12% | 0.67 / 0.70 / – / – | 68 / 25 / 7 / 1 | 0.13 | 0.964 |
| r7 hot warmth, vibrancy | 8% | 0.16 / 0.35 / 0.44 / 0.43 | 61 / 30 / 4 / 4 | 0.24 | 0.954 |
| r8 | 7% | 0.20 / 0.43 / 0.44 / – | 62 / 31 / 4 / 4 | 0.18 | 0.945 |
| r9 | 11% | 0.20 / 0.41 / 0.40 / 0.48 | 63 / 28 / 6 / 4 | 0.15 | 0.936 |
| r10 two-part streak | 46% | 0.20 / 0.41 / 0.41 / 0.43 | 63 / 28 / 6 / 4 | 0.16 | 0.934 |
| final, 10 s (44–54) | 53% | 0.34 / 0.42 / 0.42 / 0.43 | 61 / 26 / 7 / 6 | 0.16 | 0.936 |
| V1 | 57% | 0.37 / 0.48 / 0.44 / 0.39 | 63 / 22 / 11 / 3 | 0.25 | 0.934 |

"–" means the arm never falls to a fifth inside the frame.

### Other study.py numbers (final clip against V1)

- Mean brightness 0.132 (V1 0.140); variation 0.13 (V1 0.22).
- Saturation of lit pixels 0.40 (V1 0.28).
- Movement 0.161 short-sides/s (V1 0.135).
- Three changes above 0.36: 0.41, 0.41 and 0.45 (V1 none above 0.40).
- Arms together: up-down 0.42 (V1 0.49), left-right 0.16 (V1 −0.05), vertical-horizontal −0.30 (V1 0.40).
- Brightness vs loudness r 0.54 at +33 ms (V1 0.55 at +300 ms).

### What I think the remaining gaps need (for your call; not started)

1. **Smoke structure (largest gap).** The ribbons come from the flame's few thick strands, which the flow only bends. Blur changes their softness, not their shape. My recommendation: emit from a wider area around the flame and add a finer flow octave, so the flow makes the folds, wisps and edges. Confidence: moderate. It is a shader change, not a setting.
2. **Dominant-colour change rate** (1.6 against 11 per second). The zones drift with the smooth phase. V1 changes colour on almost every pulse. Moving the zone field on each pulse would follow the existing pulse list.
3. **The centre mass.** The densest smoke sits at the centre (`light_radius` weighting plus the flame's centre), so it reaches 0.7–0.85 there.
4. **The 9:16 up/down arms' far end.** These are the master's horizontal streaks; a longer `h` tail is a setting change.

The hatch's effect on lasting fine structure (02:40 section) still holds.

### Files (all under `out/phase2/v1/`; regenerated by `viz/dev/phase2a_deliverables.sh`)

- Clip: `clip_44.000_54.000_1080p_30fps_9x16.mp4` and `…_16x9.mp4`, plus their contact sheets.
- 48 consecutive frames, ours 46.0–47.6 s beside V1 from 4.10 s: `v1_48_frames_vs_reference.jpg`.
- Four stills beside V1 (73.5 / 56 / 49 / 84 s against f0001 / f0099 / f0191 / f0300): `v1_stills_9x16_vs_reference.jpg`, `stills/side_*.png`, `v1_stills_16x9.jpg`.
- Studies: `study/final_30fps_shape.txt` (shape_check), `study/final_30fps.txt` and `study/final_30fps/` (study.py). V1 through the same tools: `study/shape_baseline.txt`, `study/v1_reference.txt`.
- Sheets: `rounds/round_23.jpg`, `v1_hatch_strengths.png`, `v1_live_vs_final.png` (now 720p), `v1_texture_crop_2x.png`.
- Checks and logs: `live_benchmark_30fps.txt`, `stateless_check.txt`, `deliverables_log.txt`; live-vs-final diagnosis in `live/diag/`.
- New scripts: `viz/dev/shape_round.sh`, `viz/dev/frames48_sheet.py`, `viz/dev/stateless_check.py`.

## Update 2026-12-04 02:40 IST: pulse list (PLAN §6.8), every-frame numbers, 30 vs 60 fps

This section supersedes the motion numbers further down. They were measured on the onset-driven version, before the pulse list, and with the earlier `compare.py motion` only.

### What changed

- **Pulse list as an engine primitive** (`params.Pulses`, `[looks.*.pulse]`): times and strengths for the whole song, worked out at load.
  - `source` is either a feature's peaks or `"clock"` (a seeded irregular clock with gaps of `gap_min`–`gap_max`, for V4 later). V1 uses the song's `pump` peaks (prominence 0.05 × its 95th percentile, gaps ≥ 0.12 s).
  - That gives 3.43 pulses/s in the intro, 3.89 in section A, 2.4 in the lift and climax, and 0.72 in the breakdown.
- **Everything is driven from the list** (`params.Drive`, `[looks.v1.drive]`):
  - each pulse jumps the flow phase by `kick` (0.75), settling over `kick_decay` 0.08 s; `drift` is 0.8 per second between pulses;
  - exposure flashes up in about a frame and down over 2–3 (`flash_attack` 0.015 s, `flash_decay` 0.06 s);
  - each pulse picks a new colour cast from the V1 palette (`tint`);
  - each half-arm fires flares on its own random 30% of pulses, 0.27–0.57 s long (8–17 frames at 30 fps). The arms' slow part is off a set share of the time. The master's left/right arms (V1's up/down) share half their choices.
  - Frames still depend only on time: two renders of 61.25 s are byte-identical (`e34f7d16…`), and refinement converges bit-exactly to the final-tier frame.
- **Core never goes out.** The core point is steady (`core_gain` 1.0, size 0.003) and feeds the streak arms, so the arms follow their own flares rather than the core's swell. The slow swell is in a soft halo, following `level_slow` (loudness smoothed at attack 0.3 s / release 0.5 s) raised to `core_contrast` 4.
- **Slow brightness** follows the same `level_slow` curve; the fast part is the pulse flash.
- **Smoke life** is 1.0 phase units, so it is replaced within about half a second. Soften went from 0.001 to 0.0025.
- **`render.py --fps`** sets the export frame rate; the settings default stays 60. Clip names now carry the frame rate. The shutter is 0.5 of a frame at both rates, so **the 30 fps version has twice the blur time** (1/60 s against 1/120 s).

### Numbers next to PLAN §10's V1 column

Measured with the reviewer's tool, `refs/motion_study/study.py --cross 0.5 0.5`, on every frame. Section A clip 0:44–0:54, 9:16, final quality.

| | V1 (PLAN §10 / study.py) | Ours, 30 fps | Ours, 60 fps (in seconds) |
|---|---|---|---|
| Mean brightness | 0.14 | 0.124 | 0.124 |
| Near-black share | 26% | 38% | 38% |
| Saturation of lit pixels | 0.28 | 0.32 | 0.33 |
| Whole-picture brightness variation | 0.22 | 0.15 | 0.15 |
| Hard changes per second | 4.6, regular | 3.9 pulses/s (song's pump), irregular | same pulses |
| Fine structure, frame to next: median / 10th pct | 0.934 / 0.819 | 0.944 / 0.815 | 0.978 / 0.909 per 1/60 s (not comparable per frame) |
| Calm vs busy change per frame (10th / 90th pct) | 0.027 / 0.181 | 0.018 / 0.185 | 0.008 / 0.091 per 1/60 s |
| Fine structure left after 0.1 / 0.2 / 0.5 / 1 / 2 s | 0.66 / 0.36 / 0.24 / 0.25 / 0.24 | 0.76 / 0.59 / 0.35 / 0.21 / 0.22 | 0.76 / (0.25 s) 0.53 / 0.34 / 0.21 / (2.5 s) 0.20 |
| Typical movement, short-sides per second | 0.135 | 0.115 | 0.080 |
| Large sudden changes | none above 0.40 | 4 just above 0.33 | 1 at 0.26 |
| Half-arm brightness variation | 0.70–0.97 (0.69–0.99) | 0.75–0.87 | 0.75–0.86 |
| Half-arm absent | 20–34% | 23–32% | 23–31% |
| Arm flares per second, width* | 0.7–1.5, 8–17 frames (*my count on V1: 0.7–1.2/s, 6–9 frames) | 1.3–1.6/s, 6–7 frames | 1.3–1.6/s, 6–7 frames (at 30) |
| Arms together: up-down / left-right / vertical-horizontal | 0.49 / −0.05 / 0.41 | 0.37 / −0.04 / 0.10 | 0.38 / −0.04 / 0.10 |
| Core: 5th–95th pct, variation | 0.41–0.93, 0.25 | 0.75–0.95, 0.07 | 0.75–0.95, 0.07 |
| Core swells per second* | about 0.7 (*my count: 0.80) | 0.80 | 0.80 |
| Picture brightness vs loudness | r 0.55 at +300 ms | r 0.59 at +33 ms | r 0.54 at +33 ms |
| Core vs loudness | r 0.54 at +300 ms | r 0.69 at +67 ms | r 0.63 at +100 ms |
| Sharpness (detail ÷ brightness) | 0.011 | 0.028 | 0.027 |

\* The flare and swell counts are my own peak count on `series.npz` (peaks above 30% of the 95th percentile, width at half height). Applied to V1, that count gives 0.7–1.2/s and 6–9 frames, narrower than PLAN's 8–17. Compare like with like: ours 1.3–1.6/s and 6–7 frames against V1's 0.7–1.2/s and 6–9 frames.

**The user's cross-hatched texture is part of these numbers.** With it and the grain switched off (diagnostic run, 540p, previous values), the lasting fine structure rises to V1's level (0.25 after 2 s), but half-second persistence gets worse (0.43). The texture accounts for about half our fine detail: sharpness 0.039 with it, 0.019 without. V1 has no such texture, so it is the main reason our sharpness and long-term persistence differ from V1's.

### Pulses land on the same song times at 30 and 60 fps

`dev/pulse_timing.py` finds brightness jumps in each clip and matches them to the pulse list.

| | Pulses in the clip | Matched within one frame | Offset (frame start − pulse), median / range |
|---|---|---|---|
| 30 fps | 39 | 34 | +10.0 ms / −13.3..+20.0 ms (a frame is 33 ms) |
| 60 fps | 39 | 39 | +3.3 ms / −3.3..+13.3 ms (a frame is 17 ms) |

The 5 unmatched pulses at 30 fps come within 0.12 s of a neighbour, so their two flashes merge into one jump at 30 fps. Frames sample the middle of their display interval, so the offset is under half a frame on average at both rates.

### Files

All under `out/phase2/v1/`:
- `clip_44.000_54.000_1080p_60fps_{9x16,16x9}.mp4` and `clip_44.000_54.000_1080p_30fps_{9x16,16x9}.mp4`;
- contact sheets of the 60 fps versions;
- `study/final_30fps/` and `study/final_60fps/` (metrics.png, frame sheets, series.npz), with stdout in `study/final_*fps.txt`. V1 through the same tool is in `study/v1_reference/`;
- 24-frame strips: `motion_pictures/clip_44.000_54.000_1080p_30f_24_consecutive_frames.png` and `motion_pictures/AQP8gx…_24_consecutive_frames.png`;
- stills at 73.5 / 56 / 49 / 84 s against f0001 / f0099 / f0191 / f0300: `v1_stills_9x16_vs_reference.jpg`, `v1_stills_16x9.jpg`;
- round sheet `rounds/round_20.jpg`, `v1_hatch_strengths.png`, `v1_live_vs_final.png`, `v1_texture_crop_2x.png`.

Everything is regenerated by `viz/dev/phase2a_deliverables.sh`. Tuning runs (540p, 30 fps) are in `study/try*.txt`, produced by `viz/dev/study_clip.sh`.

**Live:** 960×540, frame median 11.2 ms; synced 0.1% over budget. The pipelined interval was 8.1% over in this run, straight after a long render; it was 1.6% before. It is sensitive to heat. **Export:** 136–141 ms per 1080p frame.

### Still different from V1, ranked

1. **The core region sits bright** (0.75–0.95 against 0.41–0.93), so its swell barely shows (variation 0.07 against 0.25). It is also not late enough behind loudness (+67 ms against +300 ms), because the fast flash dominates the centre region.
2. **Colour.** Lavender and blue, with no amber or magenta share (1% against 10%). V1's casts reach amber; ours stay in the blue-violet half of the palette most of the time.
3. **Pulses come from this song's pump.** They are slightly fewer (3.9/s against 4.6/s) and irregular where the pump skips a beat; V1's are regular. That follows the song, as specified.
4. **Smoke lingers slightly** within half a second (0.59 after 0.2 s against 0.36). The lasting floor matches when the user's texture is off.
5. **Arms.** They flare a little more often and shorter than V1's by my count, and vertical/horizontal are less related (0.10 against 0.41). Pairs match well.
6. **Brightness variation** is 0.15 against 0.22, and near-black is 38% against 26%.
7. **Sharpness** is about 2.5× V1's, mostly the user's hatch texture.

### Questions this update raises

1. **30 or 60 fps:** PLAN §13 #11 records 30 as your decision. Both clips are here for the user to confirm by eye. The settings still say 60, as you asked.
2. **Regular pulse:** should the pump's skipped beats be filled to give V1's regular rhythm? That would be a grid-like fill, which I haven't done.

## Verdict

After the user's notes ("the cross remains the same all the time", "colloidal… wiggling instead of fluid and smoke", "a little too fast") I rebuilt V1's motion. The rebuild is stateless and driven by the song.
- **Kick and settle:** reached. In a 10 s section A clip, the fine-structure frame-to-next similarity is 0.946 median / 0.800 at the 10th percentile, against V1's 0.932 / 0.819. 30% of frame pairs fall below 0.90 (V1: 38%), and holds sit at 0.978 (V1: 0.960).
- **Smoke:** reads as smoke. Material is now carried along a flow and stretches into filaments with folds and voids; it no longer wobbles in place.
- **Cross:** only exists where light is hot. Each half-arm flares and vanishes on its own (off 37–47% of frames; V1 20–34%).
- **Speed:** drift between kicks is 0.062 frame heights/s (V1: 0.070). The previous version drifted at 0.129.

What still differs is ranked in §7. The largest gaps:
- colour zoning: lavender dominates, without V1's warm and blue regions;
- composition: an even veiny web, where V1 has glowing volume round a hot centre;
- the pulse is irregular, because it follows this song's detected onsets rather than a grid;
- brightness and core swing less than V1's (0.13 / 0.11 against 0.22 / 0.25).

Kick and settle, and smoke that reads as smoke, **are reachable with stateless frames**. §1 says how.

## Deliverables (all under `out/phase2/v1/`)

| Deliverable | Path |
|---|---|
| `viz/compare.py` with `extract`, `palette`, `score`, `side` and now **`motion`** (refs/motion_study method folded in) | `viz/compare.py`; palette `viz/palettes/v1.json` |
| **Motion table, reference vs our final clip, side by side** | §3 below; raw output in `deliverables_log.txt` |
| **24 consecutive frames, ours and V1** | `motion_pictures/clip_44.000_54.000_1080p_9x1_24_consecutive_frames.png`, `motion_pictures/AQP8gx…_24_consecutive_frames.png`; time-slices `motion_pictures/*_timeslice_col.png` |
| Arm and core statistics for the final clip | §3 |
| Four stills beside V1 frames of similar composition (9:16), plus the same four in 16:9 | `v1_stills_9x16_vs_reference.jpg`, `v1_stills_16x9.jpg` (moments 68.5 / 45.5 / 50.5 / 78.5 s, picked by `dev/v1_pick_moments.py` against f0001 / f0099 / f0191 / f0300) |
| 2× texture crop against `refs/texture_crops_2x.jpg` top-left | `v1_texture_crop_2x.png` |
| 10 s clip with the song from section A (0:44–0:54), both orientations, contact sheets | `clip_44.000_54.000_1080p_{16x9,9x16}.mp4`, `…_contact.jpg` |
| Live vs final, same moment; live benchmark | `v1_live_vs_final.png`, `live/benchmark.txt` |
| Cross-hatched texture at three strengths | `v1_hatch_strengths.png` (0.6 / 1.2 / 2.4) |
| Round sheets | `rounds/round_01…19.jpg` |

## Commands (from `viz/`)

```bash
cd "/Users/amoghshet/Documents/TMG Viz/viz"
./dev/phase2a_deliverables.sh
../.venv/bin/python compare.py motion "$(ls ~/Downloads/AQP8gx*.mp4)" ../out/phase2/v1/clip_44.000_54.000_1080p_9x16.mp4 --out ../out/phase2/v1/motion_pictures
./dev/motion_clip.sh 46 52
../.venv/bin/python live.py --benchmark 20 --start 44
```

- `dev/phase2a_deliverables.sh` regenerates every deliverable, about 5 min.
- `compare.py motion` gives the motion table and pictures.
- `dev/motion_clip.sh` is the quick 540p motion check I used for tuning.
- `live.py --benchmark` measures the live tier.

## To watch V1 live (for the user)

```bash
cd "/Users/amoghshet/Documents/TMG Viz/viz" && ../.venv/bin/python live.py --start 44
```

Press **V** for the 9:16 view.

**Centre flare on/off (updated 2026-12-04 03:58 IST).** V1 is C, the haze with the centre flare on pulses, as approved.
- Press **C** while the song plays to switch the flare off (A, haze only) and on again.
- The window title shows `[centre flare ON]` or `[centre flare OFF]`.
- The saved setting is `centre_flare = true` in `[looks.v1.drive]` of `viz/timeline.toml`. Saving the file with `false` also switches it.
- This setting is the only switch. Proof (`out/phase2/v1/switch_proof/proof.txt`, 44–54 s, 1080p, both orientations):
  - on matches `out/review_tests/haze_2026-12-04/C_haze_with_centre_flare_*.mp4` on 300 of 300 frames;
  - off matches `A_haze_only_*.mp4` on 300 of 300 frames.
- The on-state clips are the V1 deliverable: `out/phase2/v1/clip_44.000_54.000_1080p_{9x16,16x9}.mp4`.

Things to judge:
- Does the smoke move like smoke now?
- Is the kick on each pulse too strong or too weak? (`[looks.v1.drive] kick`; drift between pulses is `drift`.)
- Do the arms flare and die convincingly?
- Is the texture strength right?

## 1. What changed (all in response to the measurements)

**Song-driven phase** (`params.Drive`, `[looks.v1.drive]`):
- **Kick curve.** At settings load, a kick curve is built from the song's `onset` envelope. Only pulses above `threshold` count; each rises at once and decays over `decay` = 0.05 s.
- **Phase.** The curve is integrated over the whole song into a phase whose rate is `drift` (0.1 per second) plus `kick` (8.0) × kick. Everything in the look moves by this phase, not by clock time: the transforms' drift, the smoke flow, the seams, the arm gains, the colour cast, the hatch dither and the film grain.
- **Result.** A pulse makes the phase race for a few frames, so the smoke is hit and re-forms. Between pulses it creeps.
- **Stateless.** Frames look the phase up at their own time. Two separate renders of 61.25 s are byte-identical (`76dfb8b0…`), and pause-to-refine still converges bit-exactly to the final-tier frame.

**Light follows a softer flare** (`flare_attack` 0.06 s, `flare_decay` 0.35 s, normalised like the kick):
- Picture brightness (`flash`), the core and the colour cast all follow it.
- The core's flare term is `flare^core_contrast` (3), because this song's onsets in section A are frequent and even. Without it the core sat permanently at white.

**Smoke** (`viz/shaders/flame.vert`, rewritten):
- **Emission.** Each point is emitted from the flame at its emission phase, with transform coefficients evaluated per point. It is then carried along a 2D curl-noise flow (two octaves, `flow_scale`, `flow_evolve`) for its life (`life` = 2 phase units, `flow` = 0.7 frame heights per unit) and fades with age (`fade_pow`).
- **Consistent paths.** Flow steps sit on a fixed phase grid, so a point's path is the same from frame to frame. That is true advection, which is why structure now stretches into filaments with folds and dark voids instead of wobbling.
- **Re-emission.** When a point's life ends it is re-emitted at a new flame sample, invisibly, at zero light.

**Cross from light only:**
- The points that were pulled onto the axes at a fixed share are gone (the `cross_*` settings were removed).
- Arms now come only from the streak filter acting on hot light (the core and bright folds).
- Each half-arm has its own gain, moved by the phase (`arm_off`, `arm_speed`, `arm_pair`, `arm_contrast`), so arms flare, shorten and vanish independently.
- **Engine bug fixed on the way.** The streak passes were weighted so that arms fell off as 1/distance, which left only a short "+" at the core. They now fall off as exp(−distance/length). This also changes the pattern look's streaks; its still at 18.5 s now has mean 0.1054.

**Texture moves with the music:**
- The hatch dither and the film layer (grain, dust, hairlines) are re-seeded by phase (`hatch.step` 0.5, `grain.step` 0.1). They hold between pulses and re-form on them.
- Before, they changed every frame, and that alone kept frame-to-next similarity at about 0.82 when V1 holds at about 0.96.

**Other:**
- Halo down to 0.01; core 0.012 in size, dim at rest.
- Light radius 0.45, vibrancy 1.25 (saturation 0.31), exposure 0.026.

## 2. Scorecard (`ref_metrics.py` definitions)

| | Mean | Near-black | Sat. (lit) | Hues | Motion (mean change) |
|---|---|---|---|---|---|
| V1 video | 0.140 | 26% | 0.28 | blue 43, violet 36, magenta 10% | 0.0128 |
| Our clip 0:44–0:54, 9:16 | 0.148 | 31% | 0.31 | blue 49, violet 46, magenta 4% | 0.0099 |
| Our clip, 16:9 | 0.148 | 31% | 0.31 | blue 49, violet 46, magenta 4% | 0.0095 |

Single frames now swing in colour on pulses: blue 93% in one still, violet 98% in another. V1 swings too (lavender, amber, blue). Its swing reaches amber and magenta; ours mostly doesn't.

## 3. Motion, arms and core: V1 against our final clip

Measured with `compare.py motion`, 30 fps, 9:16. Our clip is `clip_44.000_54.000_1080p_9x16.mp4`.

| Measure | V1 reference | Ours (final) | Ours (before rebuild, same clip times) |
|---|---|---|---|
| Fine-structure similarity +1 / +3 / +6 frames | 0.91 / 0.66 / 0.36 | 0.92 / 0.76 / 0.59 | 0.81 / 0.57 / 0.42 (boiling texture) |
| Fine-structure similarity after 0.5 s | 0.24 | 0.34 | 0.31 |
| Whole-picture similarity after 0.5 s | 0.86 | 0.90 | 0.95 |
| Frame-to-next: median / 10th pct | 0.932 / 0.819 | 0.946 / 0.800 | 0.816 / 0.742 |
| Frame pairs below 0.90 (kicks) | 38% | 30% | n/a (flat) |
| Similarity in holds (upper half) | 0.960 | 0.978 | n/a |
| Repeat period of the similarity | 6 frames (r 0.73) | 14 frames (r 0.32) | 3 frames (texture flicker) |
| Drift speed, frame heights/s | 0.070 | 0.062 | 0.129 |
| Mean frame-to-frame change | 0.0128 | 0.0102 | 0.0087 |
| Picture brightness variation | 0.22 | 0.13 | 0.05 |
| Core brightness variation | 0.25 | 0.11 | 0.02 |
| Core follows loudness (r, lag) | 0.54, +300 ms | 0.18, +333 ms | 0.12, −400 ms |
| Arm up: variation / off | 0.87 / 34% | 1.10 / 47% | 0.18 / 0% |
| Arm down | 0.95 / 30% | 1.00 / 37% | 0.22 / 0% |
| Arm left | 0.70 / 20% | 1.08 / 39% | 0.33 / 0% |
| Arm right | 0.97 / 28% | 1.08 / 43% | 0.25 / 0% |
| Arms together: up-down / left-right / vert-horiz | 0.49 / 0.00 / 0.40 | 0.36 / 0.32 / 0.49 | 0.07 / 0.24 / 0.23 |
| Centre region display value, 5th / 50th / 95th pct | 0.42 / 0.64 / 0.93 | 0.66 / 0.84 / 0.95 | n/a |

Frame-to-next similarity, first 60 frames (×100):
- **V1:** `99 … 98 91 94 97 97 95 84 81 87 95 97 96 85 84 85 94 97 97 96 85 79 86 93 96 95 82 80 85 93 97 97 94 …`
- **Ours:** `85 85 93 90 83 92 95 91 94 96 97 97 92 92 76 88 95 96 58 75 90 95 97 98 99 99 99 88 76 88 93 96 …`

Both show dips over 2–3 frames followed by holds. V1's dips come every ~6 frames, regularly. Ours follow this song's detected onsets, so they are irregular, and some kicks are deeper (0.58).

## 4. Rounds after the feedback (sheets `rounds/round_16…19.jpg`; measured iterations in between)

| Step | Change | Measured result |
|---|---|---|
| 16 | Rebuild: flame emitters + flow advection, onset-driven phase, drawn cross removed, per-arm gains | Soft mass centred on the core; no arms (streak fell off as 1/distance) |
| (sweep) | Flow 0.12 → 0.7, gentler fade, sharper emission | Smoke with stretched wisps, folds, voids (`survey/flow1.jpg`) |
| (fix) | Streak weighting to exp(−d/L) | Long thin arms from the core (`survey/streakgain2.jpg`) |
| 17 | Kick 6, decay 0.12, film layer on phase | Kicks 53%, holds 0.924: continuous turmoil |
| (tune) | Kick 12, decay 0.05 | Too violent (10th pct 0.59, 2× V1's change) |
| (tune) | Kick 6→8, light on a smoothed flare | 1080p: median 0.944/0.813, holds 0.974 |
| 18 | Halo was a constant saturated ball; reduced; core dim at rest; flare^3 | Core variation 0.02 → 0.11 |
| (tune) | Per-arm contrast and speed | Arm correlations from 0.80/0.45 to 0.36/0.32 |
| 19 | Final values | Table above |

## 5. Live tier for this look

960×540 at 0.5 pt/px (`live/benchmark.txt`):

| Stage | Median / p95 |
|---|---|
| Points (GPU) | 4.8 / 5.4 ms (heavier: flow advection, per-point coefficients) |
| Lens (GPU) | 5.0 / 6.0 ms |
| Frame | 11.2 / 12.3 ms |
| Interval as live | 11.1 / 15.6 ms |

Over budget: 0.7% (1.6% pipelined). Peak RSS 151 MB.

`v1_live_vs_final.png` shows the live tier grainier but with the same composition. A 1080p export frame takes 127–147 ms, so a full song is about 30–36 min (extrapolated).

## 6. Deviations from PLAN.md (cumulative for 2a)

1. **Generator.** V1 uses a flame emitter plus flow advection, not §6.1's strings/sheets/cloud. The strings generator remains for `[looks.pattern]`.
2. **Audio-driven motion now, not in Phase 4**, for this look, per the reviewer's follow-up. Brightness, core, colour cast, flow, arms and texture all follow the song's onset pulses and level. The full routing table (§7.2) is still Phase 4.
3. **§6.5 additions.** A resolve stage (log density, density estimation, vibrancy) and hatch arms. Fringe comes after the grade.
4. **Live tier** is 960×540 at 0.5 pt/px.
5. **Pattern look output changed** (streak weighting fix, fringe order); it is still a neutral test pattern.

## 7. What still differs from V1, ranked (and what still looks computer-generated to me)

1. **Colour zoning.** V1 has distinct warm (amber, peach) and cold (blue) regions in one frame, and its swings reach amber. Ours is lavender-dominated: the swing goes blue↔violet and magenta stays at 4%. Smoke carried from different transforms mixes their colours.
2. **Composition and centre.** V1 gathers glowing volume round a hot centre that swings dim to white (centre 0.42–0.93). Ours spreads an even web of veins over the frame, with the centre at 0.66–0.95. **The single-scale curl flow's cell-like web of voids reads as computer-generated to me** in some frames (e.g. t = 78.5 s).
3. **Pulse regularity.** V1 kicks every ~6 frames, an eighth note of its music. Ours kicks on this song's detected onsets, which in section A are irregular: period 14 frames, r 0.32. A regular pulse would need either a grid (the user said nothing locks to the beat) or a steadier feature than onsets. This is your call.
4. **Light swing.** Picture brightness variation is 0.13 against 0.22, and core 0.11 against 0.25. The core follows loudness only weakly (r 0.18 against 0.54), because ours is driven more by onsets than by loudness. Section A of this song is also steadier in loudness than V1's music.
5. **Arms.** Ours are off more often (37–47% against 20–34%). Left and right arms correlate 0.32 where V1's don't (0.00), because ours are streaks of one shared core. V1's arms behave as if independent of any single source, perhaps structure along the axes rather than lens streaks. The brief asked for arms from light, so I kept them as streaks.
6. **Structure persistence.** Our fine structure survives longer between pulses (+6 frames 0.59 against 0.36; holds 0.978 against 0.960).
7. **Montage.** V1 crossfades between different nebulae; we don't.
8. **Texture.** The hatch grid is regular by construction (user request). V1's texture is compression blocks.

## 8. Settings added or changed in this pass (all in `viz/timeline.toml`)

- `[looks.*.drive]`: `source`, `threshold`, `attack`, `decay`, `flare_attack`, `flare_decay`, `drift`, `kick`, `flash`, `tint`, `tint_speed`, `arm_vary`, `arm_contrast`, `arm_off`, `arm_speed`, `arm_pair`. The pattern look has the drive off.
- `[looks.v1.flame]`: `life`, `flow_steps`, `flow`, `flow_scale`, `flow_evolve`, `fade_pow`. `evolve_speed` is now per unit phase. `cross_*` removed.
- `[looks.*.light]`: one core formula, `core_floor`, `core_level`, `core_pump`, `core_kick`, `core_contrast` (replacing `pump_floor` and `pump_amount`).
- `[looks.*.lens]`: `hatch.step`, `grain.step`.

Where the values come from: the motion and arm values were set by measuring against V1 with `compare.py motion`; the rest by eye against V1 frames. The hatch defaults are for the user to pick.

## 9. Not verified

- How it feels live at 60 fps with sound. I measured clips and looked at strips, but never watched it play.
- Other sections of the song. Section A only; the drive responds to whatever onsets each section has.

## 10. Open questions

1. Is irregular, onset-driven kicking acceptable? Or should V1's regular eighth-note pulse be imitated from a steadier feature? A grid is excluded unless you say so.
2. Hatch strength: 0.6, 1.2 or 2.4?
3. Montage crossfades (a new nebula every few seconds), or one evolving smoke?
