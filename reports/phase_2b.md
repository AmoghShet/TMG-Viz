# Phase 2b report: the V4 look (prism cross), and V1's on/off switch

**Written:** 2026-12-04 04:26 IST · **Updated:** 2026-12-04 05:06 IST (V4 = r04 plus a bass layer; see the last section) · **Builder session** · Spec: the reviewer's message after the user approved V1 as C; `PLAN.md` §3 (V4), §6.1, §6.3, §6.8, §8, §10; `refs/motion_study/FINDINGS.md` §1 and §5; `VISUALISER_refs_analysis.md` (V4).

## Status

- **Part 1, V1 switch: done and proven.** `centre_flare = true / false` in `[looks.v1.drive]` is the only switch.
  - Key **C** in the live window flips it while the song plays.
  - The window title shows `[centre flare ON]` or `[centre flare OFF]`.
- **Part 2, V4: built as its own look (`[looks.v4.*]`).** It reads as V4 in its structure: a persistent cross whose half-arms flare on their own, matter re-forming about five times a second, and a burst of straight rays. It is not yet close in its matter, colour or burst; see "What still differs" below.
- **Rounds:** a three-sheet generator survey, then 9 rounds.
- **V1 is unchanged by V4:**
  - The re-proof gives on = C and off = A, on 300 of 300 frames in both orientations.
  - A V1 still is byte-identical before and after the V4 code.

## Part 1: V1 on/off switch

- **Settings:** `[looks.v1.drive]` now has `centre_flare = true`, `centre_gain = 3.0` and `centre_matter = 2.0`. With `centre_flare = false` the flare's gains are not used, so the picture is A. Nothing else turns it off.
- **Live:**
  - Key **C** flips the setting in memory and prints the new state.
  - Saving `timeline.toml` with the setting changed also switches it, through the existing reload.
- **Proof** (`viz/dev/switch_proof.sh`, 44–54 s, 1080p, both orientations, decoded-frame checksums):

| | 9:16 | 16:9 |
|---|---|---|
| Switch on vs `C_haze_with_centre_flare_*.mp4` | 300 / 300 | 300 / 300 |
| Switch off vs `A_haze_only_*.mp4` | 300 / 300 | 300 / 300 |

- The on-state clips are the V1 deliverable: `out/phase2/v1/clip_44.000_54.000_1080p_{9x16,16x9}.mp4`. The A-state clips are moved to `out/phase2/v1/superseded_0347_A_baseline/`.
- Proof files: `out/phase2/v1/switch_proof/proof.txt`, and after V4, `out/phase2/v4/final_log.txt`.
- Snapshot: `snapshots/20261204_0357_V1_approved_C_with_switch`.

## Part 2: what I built for V4

**Engine** (on the same primitives as V1; frames stay stateless):
- **`shaders/prism.vert`, a new point generator.** It works in the 9:16 view's own coordinates and turns into the master at the end, so V4's upright strings stand upright in 9:16. Its populations, by string:
  1. **Fibres.** The flame chaos game runs at the current shape state's phase. Each string is either shaped into the state's skeleton (`skeleton` = share) or falls freely as the flame does, offset per state (`wander`). It is drawn as a dotted string (`string_points`, `string_length`, `string_spread`) along the skeleton's direction: vertical in curtains, radial in fans.
     - Skeletons: curtain; fan above the horizon; fan below it; a pyramid above and below, with the two sides different; a tilted streak with a bright head; and a bare cross, where the matter almost goes out.
     - Fans have a skewed apex and an uneven base.
     - A share of strings is mirrored left to right (`mirror`).
  2. **Horizon.** A dotted line with sparkles that re-seed at each re-form. Each half follows its own arm flare.
  3. **Beam.** The cross's vertical beam as matter: a thin core in a wider glow. Each half follows its arm, so the cross persists and flares as V4's does.
  4. **Burst rays.** Straight rays at random angles, new for every burst. They are lit only during a burst, which is one white frame (`white` 0.034 s) and then an afterglow (`afterglow` 0.05 s).
- **`params.Prism`.** Each pulse starts a new shape state: a seeded skeleton choice and parameters, and a flame phase `jump` 1.7 from the previous one. A frame dissolves from the previous state into the current one over `morph` 0.05 s (1–2 frames). The state then creeps slowly (`creep` 0.4 phase/s).
- **`shaders/chaos.glsl`.** The chaos-game step is now shared by `flame.vert` and `prism.vert`. V1's output is byte-identical after the move.
- **`Drive.arm_pair2`.** It couples the second pair of half-arms, using its own random stream so V1's draws are untouched. V4's partner arms move together loosely (0.49 and 0.58), and the two pairs stay independent.
- **`palettes/v4.json`.** Colours sampled from V4 by `compare.py palette --cross 0.5,0.5`: hot (core) and arm colours.
- **Live:** V4 costs 13.9 ms per frame (median; 95th percentile 16.5 ms) at the live tier, against the 33 ms budget (`viz/dev/v4_live_timing.py`).
- **Stateless:** two separate renders of 17.8 s (a burst frame) are byte-identical, and four live passes refine to exactly the final-tier frame (`out/phase2/v4/checks/stateless`).
- **Snapshot:** `snapshots/20261204_0420_V4_r09`.

**Choices where V4 does not decide** (I built the reference's behaviour; each of these is open for you and the user):
1. **What drives the re-forms.** The song's pulse list: pump peaks, prominence 0.05, gaps of at least 0.1 s.
   - In 0–20 s that is 4.3 re-forms per second, at gaps of 4.5–9 frames (10th–90th percentile).
   - V4 has 5 per second at 3–10 frames.
   - Pulses come from the music, so the rhythm follows the intro's pump rather than V4's irregular clock. A seeded irregular clock (`pulse.source = "clock"`) is the alternative.
2. **How often each skeleton appears.** Curtain, fan above, fan below and pyramid have weight 1 each; tilted streak and bare cross 0.5 each. V4's own frequencies are not measured.
3. **How often bursts fire in our song.** I set them on the song's strongest hits (top 0.5%, at least 6 s apart), which puts bursts at 17.8 s and 25.4 s in the intro.
   - V4 has one big burst and three smaller events in 32 s.
   - PLAN §8 also puts the big spray at the 2:04–2:08 noise burst, which is in V1's section. That belongs to the phase-5 timeline.
4. **Burst colour.** The afterglow runs across V4's sampled palette, violet to magenta. V4's afterglow also shows warm and green fringes, which are not in the sampled palette, so I did not add them.
5. **Arm flares.** They fire on 50% of pulses, 6–7 frames wide. The slow part is off 25% of the time. Pairs are coupled 0.5 and 0.55.
6. **The 0:14 dropout.** It cuts to black through the existing silence cut. PLAN §8's "texture change at 0:14.6" is not built; it is a timeline (phase 5) item.

## How I worked

**Survey** (`out/phase2/v4/survey/survey_01.jpg` to `survey_03.jpg`): one row of V4 frames, then one row per candidate at eight intro moments.

| Candidate | What I saw | Decision |
|---|---|---|
| D1, flame alone with strings | Organic, but always a centred blob | Rejected |
| D2, plain parametric skeletons | Hard diamonds and rectangles, clearly computer-made | Rejected |
| D3, flame shaped into skeletons | V4's shafts and curtains, but fans pinched into spindles | Taken forward |
| D4, D3 with long strings | Better curtains | Kept as a setting |

Survey 2 widened the flame's spread and survey 3 made the fans skewed and uneven. I picked "flame fibres partly shaped into re-forming skeletons, long dotted strings".

**Rounds** (`out/phase2/v4/rounds/rNN/`: settings, 0–20 s clip at 720p in both orientations, three-column sheet, coarse_check). What I saw on each sheet:

| Round | Change | What I saw |
|---|---|---|
| r01 | Base | Re-forms every few frames. Overexposed pink-white mass at the centre; no beam. |
| r02 | Darker, stronger log, wider light, more colour, longer streak | Purple, less blowout. Beam still a 1-pixel line. |
| r03 | Beam as matter (follows the arm flares); fewer, denser strings | Grittier, with separate strands like V4's. Matter still a narrow column. |
| r04 | Skeleton as a share of strings rather than an average of positions | Fans with real rays. Saturated, crisp diamond outlines. |
| r05 | Softer skeleton mapping; weaker vertical streak | Fuzzier edges, no white bands. Matter hides the beam. |
| r06 | Fibre gain; per-state wander of the free cloud | Wider. Dimming had little effect: the beam's light came from piling up points, which the log compresses. |
| r07 | More creep in holds; fewer absent arms | Little visible change; see r06. |
| r08 | `cross_gain`: beam and horizon brightened per point | **First round where the cross reads:** beam and horizon persist, and each half flares on its own. |
| r09 | Wider, fainter matter; longer, more continuous strings; softer beam glow | Slightly better spread. Changes had flattened out, so I stopped. |

Final (r09 values) at 1080p: 0–20 s in both orientations, with sound: `out/phase2/v4/final/clip_0.000_20.000_1080p_{9x16,16x9}.mp4`.

**Final sheet** (`out/phase2/v4/final/v4_final_vs_r08_vs_reference.jpg`): V4 | r08 | final, every 0.2 s from 4.0 s, plus three 12-frame runs: two across re-forms (ours from 4.0 s and 10.2 s) and one across the burst (ours 17.6 s against V4's 4.73 s). What I see:
- **Cross:** the vertical beam and the horizon hold through the re-forms, and each half comes and goes on its own. At 5.0 s only the lower beam and the left horizon are lit; at 4.0 s only the horizon. This is V4's behaviour.
- **Re-forms:** the matter holds for roughly 4–9 frames and turns into a new shape over 1–2 frames, in both runs.
- **Burst:** one bright frame of straight rays from the centre (frame 534), then 2–3 brighter frames of matter.
  - V4's burst frame is a much bigger white-pink explosion of fibres and rays filling most of the frame.
  - Ours is dimmer, and its rays are spread too evenly around the centre (a starburst).
- **Matter:** in almost every frame it is a dense column of dotted mauve strands, mirrored left to right. V4's matter is sparser and more varied (flat fans along the horizon, a lone tilted streak, faint full-height curtains), with smooth glowing parts and more darkness around a dominant cross.
- **16:9:** the master view turns the look on its side: horizontal strings, a vertical horizon line, a horizontal beam (`clip_16x9_contact.jpg`). It still reads as a cross with streaming light, but it is V4 sideways.

## Scorecard (PLAN §10, V4 column; every frame with study.py, coarse_check and shape_check; ours = final 0–20 s, 9:16)

| | V4 (same tools) | Ours | |
|---|---|---|---|
| Mean brightness | 0.101 | 0.105 | close |
| Near-black share | 0.40 | 0.52 | ours darker |
| Saturation of lit pixels | 0.28 | 0.37 | ours more saturated |
| Brightness variation | 0.35 | 0.32 | close |
| Re-forms per second | 5.0, gaps 3–10 frames | 4.3 pulses/s, gaps 4.5–9 (mid-size jumps 5.0/s) | close |
| Fine structure frame to next, median / 10th pct | 0.901 / 0.819 | 0.849 / 0.626 | ours changes more per frame (including the 0:14 cut to black) |
| Fine structure left after 0.2 / 0.5 / 1 / 2 s | 0.36 / 0.27 / 0.26 / 0.27 | 0.39 / 0.34 / 0.37 / 0.36 | ours holds a little more (the cross) |
| Mid-size detail left after 0.2 / 0.5 s (coarse_check) | 0.42 / 0.33 | 0.44 / 0.37 | close |
| Change per frame while holding (coarse_check, 10th pct) | 0.034 | 0.015 | ours stiller between re-forms |
| Half-arm brightness variation | 0.78–0.89 | 0.57–0.78 | ours steadier |
| Half-arm absent | 24–31% | 18–28% | close |
| Arms together: up-down / left-right / vertical-horizontal | 0.59 / 0.58 / −0.02 | 0.52 / 0.59 / 0.18 | close |
| Core: 5th–95th pct, variation | 0.29–0.91, 0.32 | 0.27–0.74, 0.29 | close |
| Left-right / top-bottom mirror | 0.76 / 0.77 | 0.89 / 0.83 | **ours too symmetric** |
| Sharpness (detail ÷ brightness) | 0.029 | 0.083 | **ours 3× grittier** (dotted strings) |
| Hue: magenta / violet / warm % | 72 / 22 / 5 (warm up to 0.51 of a frame) | 94 / 6 / 0 | **colour narrower, no warm** |
| Dominant-colour changes per second | 16.7 | 0.1 | **ours holds one colour** |
| Arm far-end strength (shape_check) | 0.30–0.40 | 0.85–1.14 | ours don't taper |
| Light within 0.1 / 0.2 / 0.35 of centre | 0.09 / 0.27 / 0.56 | 0.06 / 0.22 / 0.53 | close |
| Near-white at centre: frames with none, area at 95th pct | 56%, 0.154 | 59%, 0.066 | ours smaller |

Files: `out/phase2/v4/study/final.txt`, `final_coarse.txt`, `final_shape.txt` and `final/` (frame sheets at 4.0 s and 17.6 s, metrics). V4 through the same tools: `v4_reference.txt`, `v4_coarse.txt`, `v4_shape.txt`.

## What still differs from V4, ranked

1. **The matter.** It is too uniform, too dense and too symmetric: a column of dotted strands in most frames. V4's is sparse, varied in shape, often off to one side, with smooth glowing parts. (Mirror 0.89 against 0.76; near-black 52% against 40%, because our faint light does not spread like V4's curtains.)
2. **Colour.** One mauve-magenta throughout. V4's balance swings between violet-blue and magenta many times a second, with bluish-white highlights and warm or amber touches (warm up to half a frame on its bursts).
3. **The burst.** Too weak, and its rays too even. There is no whole-frame white flash and no coloured afterglow.
4. **Texture.** Ours is three times sharper and reads as dotted "rain". V4's strands are continuous streaks with softer glow. The user likes grit, so how far to soften this is their call.
5. **The cross.** V4's arms taper (far end 0.3–0.4 of near-core). Ours run at even strength, and the beam glow is narrower than V4's column of light.
6. **Holds are too still.** Change per frame while holding is 0.015 against 0.034.
7. **Framing.** V4 is 3:4, so its horizon is relatively longer than in our 9:16. Placement within 9:16 is the user's call.

## What did not work

- **Plain parametric skeletons (survey D2):** obviously computer-made.
- **Averaging flame and skeleton positions (rounds 2–3):** halves the spread, so everything pinches to the centre. Replaced by a share of strings in r04.
- **Strong skeleton mapping (r01–r04):** piles points onto the shape edges and draws crisp diamond outlines. Softened in r05, but the shapes still read as made.
- **Brightening the cross by adding points (r03–r07):** the density log compresses a line made of many points, so it never stood out. Per-point gain (`cross_gain`, r08) works.
- **Dimming the matter against the cross (r06–r07):** changed little until the cross had its own per-point gain.
- **The vertical streak at gain 15 (r01–r04):** smeared bright matter into wide white bands. Now at 8.

## How to watch V4 live (for the user)

In `viz/timeline.toml` set `[look] active = "v4"` and save; a running live window switches within a second. Or set it first and start the window:

```bash
cd "/Users/amoghshet/Documents/TMG Viz/viz" && ../.venv/bin/python live.py --start 0
```

- Press **V** for the 9:16 view, which is the view to judge.
- Set `active = "v1"` again to return to V1.
- Key **C** only affects V1. V4's flare gains are 0, so it does nothing there.
- Things to judge:
  - Is the re-form rhythm on the intro's pump right?
  - Too gritty, or right?
  - Should the cross dominate more?
  - Is the burst at 17.8 s welcome in the intro?

## Open questions

1. **Re-form source.** The song's pump (now, 4.3/s) or a seeded irregular clock (V4's own 5/s at 3–10-frame gaps)?
2. **Bursts in the intro.** At the song's two strongest hits (17.8 s, 25.4 s) as now, only at the 2:04 noise burst, or both?
3. **Warm and green afterglow** (seen in V4's burst). Allow colours beyond the sampled palette for it?
4. **Skeleton weights.** Should any shape appear more or less often (curtains, fans, pyramids, tilted streak, bare cross)?
5. **Grit.** Keep the dotted-string texture, three times sharper than V4, or soften towards V4's continuous streaks?


## Update 2026-12-04 05:06 IST: V4 = r04 exactly, plus a bass layer behind one switch (overnight step 1)

The user picked r04 as the best V4 round ("the cross is not as visibly obvious"). They asked for a bass reaction as a layer on top. The "events come from the matter" rule is withdrawn for V4. r10, which applied that rule, read as "too chaotic, too noisy".

### Status

- **V4 = r04 exactly.** Done and proven: 600 of 600 frames, both orientations, 0–20 s at 720p.
- **Bass layer.** Built behind one switch, `[looks.v4.bass] bass_layer = true`. Live key **B**; the window title shows `[bass ON/OFF]`. With the switch off, the frames are r04 exactly (same proof).
- **Patches for the user** are in `out/patches/v4/`, 0–20 s with sound, 1080p, both orientations:
  - `v4_r04_{9x16,16x9}.mp4`, bass off;
  - `v4_r04_bass_{9x16,16x9}.mp4`, bass on;
  - the sheet beside them, `v4_reference_vs_r04_vs_r04_bass_sheet.jpg`.
- **V1 is unchanged.** The on/off proof gives on = C and off = A, on 300 of 300 frames in both orientations (`out/patches/v4_patches_log.txt`).
- **Snapshot:** `snapshots/20261204_0505_V4_r04_with_bass_layer`.

### Why the current code did not give r04, and the fix

r10 changed two things in `prism.vert`:
- The burst sprang from a fibre string rather than from the centre. The intro has a burst at 17.8 s, so the frames around it differed; this was the large difference.
- The fibre light was multiplied in a different order, which gives last-digit differences elsewhere.

The fix: `prism.vert` is back to the r09 version, which reproduces r04 when the later settings are neutral (`wander` 0, `fibre_gain` 1, `cross_gain` 1). The only addition kept is the matter output that the matter-only density channel needs.

Kept in the code, but off for V4:
- the centre flare (`centre_flare = false`), which reads that matter-only density (V1's flare uses it, and V1 stays byte-identical);
- `shape_change` (1.0 for V4).

r10's burst-from-the-fibres is removed. r09 and r10 settings files and outputs are kept:
- `out/phase2/v4/rounds/r09`, `r10`;
- `out/phase2/v4/superseded_0426_r09`, the r09 final;
- `out/phase2/v4/r10_events_from_matter_final_not_chosen`, renamed from `final` so it is clear what it is.

V4's settings are `r04_exact.toml` plus `shape_change = 1.0`, with the bass layer added.

### The bass layer

**Light:** picture brightness × (1 + `light` × sub_fast), where sub_fast is the sub band followed with 0.02 s attack and 0.15 s release, divided by its 95th percentile. This multiplies on top of the existing loudness follow; it does not replace it.

**Size:** the fibre form's size × (1 + `size` × sub_swell). sub_swell is the same follow with a 0.22 s release, so the swell has weight. Only the fibres scale, about the crossing; the horizon line, the beam and the bursts stay where they are. The form's own light falloff moves with it, so it swells as a whole. It is smooth and decided only by the song: no randomness, stateless.

**Settings:** `light` 2.5 and `size` 0.15 (each its own strength), plus the two curves in `[smoothing]`. The one switch gates both.

**By eye** (three-column sheets V4 | r04 | r04 + bass in `out/phase2/v4/rounds/r04_bass_try1` to `try3`; every 0.2 s from 6.0 s, plus runs across the bass notes at 6.47/6.71 s and 11.11/11.34 s):

| Try | Light / size | What I saw |
|---|---|---|
| try1 | 0.6 / 0.12 | The same picture, a slight lift and swell on bass notes. Too subtle. |
| try2 | 1.3 / 0.15 | Clearly swells and brightens on the notes, and no busier. |
| try3 (chosen) | 2.5 / 0.15 | The form grows about 11% and brightens on each strong bass note and settles back; the shapes and their re-forms are r04's. The strongest notes blow out a little. |

**Guard rails** (`viz/dev/v4_bass_check.py`, 0–20 s, 9:16). My definitions: picture brightness on frames where sub_fast is at least 0.6 of its 95th percentile, against frames where it is at most 0.2; size is the light-weighted radius.

| | r04 | try1 | try2 | try3 (chosen) | your mild | your strong |
|---|---|---|---|---|---|---|
| Brightness on notes / between | 1.22 | 1.43 | 1.55 | 1.65 | 1.53 | 1.98 |
| Brightness vs sub, r | +0.24 | +0.42 | +0.49 | +0.54 | +0.47 | +0.62 |
| Picture size vs sub, r | +0.25 | +0.45 | +0.52 | +0.58 | +0.48 | +0.64 |
| Size on notes / between | 1.044 | 1.080 | 1.098 | 1.112 | 1.086 | 1.138 |
| Mid-size detail left after 0.2 s (coarse_check) | 0.22 | 0.19 | 0.18 | 0.17 | | |

### What did not work, or is short of the target

- **The brightness ratio is short of your 1.7–1.8.** On my definition, your mild and strong previews measure 1.53 and 1.98 (your figures were 1.52 and 1.77), so my scale reads high at the strong end. try3's 1.65 sits between your mild and strong; on your scale it is likely about 1.6.
  - Raising `light` further gains little: 0.6 → 1.3 → 2.5 gives 1.43 → 1.55 → 1.65, because the density log and the highlight roll-off compress the lift.
  - Getting to 1.8 would need the picture to dim between notes as well, which your strong preview did by changing the loudness follow. That replaces the loudness follow rather than sitting on top of it, so I did not do it.
- **Mid-size detail after 0.2 s** dropped from 0.22 to 0.17: the swell moves the detail.
- **Picture size against the sub** became clearly positive (+0.25 → +0.58). Note that r04 was already +0.25 on my measure (your figure for r04 was −0.09).
