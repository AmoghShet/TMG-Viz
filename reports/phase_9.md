# Phase 9 report (step 14): a hand-over is a slow build-up, a short swap and a faster leave

**Written:** 2026-12-05 01:16 IST · **Builder session** · Brief: `briefs/step14_handover_build_up.md`. No look's settings, voice lead or arrangement changed. `viz/song.toml` was only read (md5 `a0718431…` before and after). The candidate `out/arrangements/song_8in_3out_candidate_20261205.toml` was only read, from a frozen copy (md5 `085ee850…`).

## Status

Built as briefed, in about 30 minutes of the 1.5-hour time box. Each stretch can now carry `fade_in` and `fade_out` beside `crossover`. Arriving looks build up inside the outgoing picture through the step-12 light sum, `crossover` swaps the lens while both are at full, and the outgoing looks then leave the new picture.

- **Today's `viz/song.toml` (no fades):** frames equal snapshot 13b's in all four usual windows: 150/150, 45/45, 45/45 and 660/660.
- **Candidate against the reviewer's prototype:** frames equal in 8 one-second windows covering build-ups, swaps and leaves, including the layered and shared-look hand-overs at 160–170 s and the 4-look outro at 205–213 s: 240/240.
  - In the one squeezed leave (118–119 s) they differ on all 30 frames, as intended. There the rules end the leave at 122.00 s, where the prototype ran to 122.06 s.
- **Frames depend on their time alone:** 8 frames from the clips (in build-ups, swaps, leaves and the three-stretch picture) equal stills rendered in their own processes.
- **Editor preview = render** at 5 times: a build-up, a swap, the three-stretch picture, a leave, and the 4-look outro.
- **`dev/test_arrangement.py`:** 65 of 65 checks pass, up from 40. The fixture and `viz/song.toml` are untouched.
- **Clips:** `out/review_tests/handover_8in_3out_2026-12-05/`, 720p, both orientations, with sound:
  - `1_chorus_into_4-bar_part_into_V2_100-130s_{16x9,9x16}.mp4`
  - `2_slow_build_into_outro_196-220s_{16x9,9x16}.mp4`
  - Contact sheets every 2 s are beside them.

**For the user to judge (what the rules give, nothing tuned):**
1. **The picture swells into every bar line,** because both looks are at full there. In the bar before the landing, the mean level is above today's 2-bar mix by a median of 22 units of 255, at most 69. At 182 s it is the same, because only V1 at 25% is new there.
   - The biggest change is the outro (211.1 s). The slow build's V2 + V3 + V1 stay in at full through the swap and leave over 3 bars, so the outro now opens at the slow build's brightness: 149 → 152, where today's mix gives 81 → 61. V2 is gone by 216.6 s.
   - The second biggest is the 4-bar V4 part (116.6 s): 97 → 102, where today's gives 52 → 57.
2. **The brightest moment is the swap into V2 at 122.25 s:** 9.96% near-white pixels. V4, V1, V3 and V2 are all in at that point. The prototype excerpt's worst was 6.8% (the reviewer's measurement, from the video at a small size); here every other hand-over stays under 8%.
3. **In 7 of the 11 hand-overs the build-up is squeezed** to the whole stretch before it, because 8 bars do not fit. The next look starts arriving the moment the current one lands, while the previous look is still leaving.
   - From 116.60 to 122.00 s, the 4-bar part's picture holds three stretches' looks the whole time.
4. **4K 9:16 fits, but tightly.** Measured at 2160p over 119–121 s with 4 looks: engine textures 2.73 GB, 1.22 s a frame. System memory free fell to 16%, and about 0.9 GB went to swap (5.6 GB of swap was already in use before the run). Close other apps before a 4K render.

## What changed

**`viz/timeline.py`**
- `fade_windows(entries, land, from_t)`: per stretch i, the build-up window (from, to) of its looks inside picture i−1, and the leave window (from, length) of stretch i−1's looks inside picture i.
  - Build-up: from max(S − `fade_in`, landing of i−1) to S.
  - Leave: from L for min(`fade_out`, next S − L); with no next stretch, for `fade_out`.
  - Raises `ValueError` naming the stretch if a window with a setting above 0 is empty or negative.
- `Timeline.set_arrangement` computes the landings and windows first and only then replaces what was set, so a refusal leaves the arrangement before it in place.
- `Timeline.looks_at(i, t)`: what picture i draws at t. It returns `looks_of(i)`, then the looks of stretch i+1 × smoothstep (build-up; 1 through the swap), then the looks of stretch i−1 × (1 − smoothstep) (leave; 1 through the swap).
  - A key already present takes the larger strength, and the picture's own base is never added.
  - Order and arithmetic follow the prototype, so frames match it bit for bit where the rules agree.
- `keys_at`, `prepare` and `render` use `looks_at`, so the engines in use, the ones kept and the ones prepared are the looks really drawn at t.
- The pool sizes are unchanged: 2 for render.py, 3 for the editor. More engines are made while more looks are drawn and released afterwards (`_trim`). `warm` is unchanged.
- The module docstring states the rules.

**`viz/arrangement.py`**
- Optional `fade_in` and `fade_out` (s, ≥ 0, absent = 0). Either above 0 on the first stretch is an error.
- They are written only when present, in time order: `fade_in`, `crossover`, `fade_out`.
- `split` gives the new boundary neither. The other edit operations leave them as they are.
- The header comment and the docstring are rewritten.

**`viz/editor.py`**
- An edit goes to the timeline before it is saved. If a build-up or leave would have no room, it is refused with the timeline's message: nothing is saved and there is no undo entry.
- A drag passing through such a position keeps showing the last position that works.
- The strip shows each build-up as the arriving look's colour rising along the smoothstep to the swap, and each leave as the leaving look's colour falling after the landing. The white swap band stays as before.
- The help text says X keeps the fades.
- No new keys.

**`viz/dev/test_arrangement.py`** and **`dev/fixtures/arrangement.toml`**
- The fixture gets `fade_in` 14.545 / `fade_out` 5.455 on five of its six hand-overs, so it covers a plain, a squeezed and a hard-cut case.
- Its last stretch gets a 35% V3 layer (the stretch before it is V3), for the shared-look case.
- It is rewritten through `dumps`.
- 65 checks, from 40 (list below).

**`viz/dev/editor_vs_render_fades.py`** (new): the editor's picture against render.py's at given times, printing what each picture holds.

## Rules as built (where the brief left a choice)

- **The swap holds the other stretch's looks only on a side that has a fade.**
  - The old picture holds the arriving looks at full during the swap only when `fade_in` > 0, since they are what built up.
  - The new picture holds the leaving looks at full only when `fade_out` > 0.
  - This keeps an arrangement without fades frame-identical. With only one of the two set, neither side pops: a side without a fade never had the other stretch's looks to drop.
- **Progress is smoothstep over each window**, as in the prototype. The leave's length is the unsqueezed `fade_out` itself, so its frames equal the prototype's bit for bit.
- **The leave of the last stretch** runs its full `fade_out`.
- **`crossover` = 0 with fades:** the build-up still ends at the start, and the cut is between the two full pictures. The fixture checks this at 127.5 s.

## Windows and looks per hand-over (candidate)

From `windows.txt` (seconds; * = the look with that stretch's own `set`). "Squeezed" means the window is shorter than its setting.

| into | look | build-up | swap | leave | drawn at the landing |
|---|---|---|---|---|---|
| 2 (14.7) | V4 | 0.00–12.98 squeezed | 12.98–14.80 | 14.80–20.26 | V4* + V4* (two settings) |
| 3 (29.24) | V4 | 14.80–27.51 squeezed | 27.51–29.32 | 29.32–34.78 | V4 + V4* |
| 4 (43.79) | V1 | 29.32–42.06 squeezed | 42.06–43.88 | 43.88–49.34 | V1 + V4 |
| 5 (72.88) | V3 | 56.60–71.15 | 71.15–72.97 | 72.97–78.42 | V3 + V1 |
| 6 (87.42) | V1* + V3 35% | 72.97–85.63 squeezed | 85.63–87.45 | 87.45–92.90 | V1* + V3 100% |
| 7 (116.52) | V4 | 100.24–114.78 | 114.78–116.60 | 116.60–122.00 squeezed (5.40 s) | V4 + V1* + V3 35% |
| 8 (123.79) | V2 | 116.60–122.00 squeezed | 122.00–123.82 | 123.82–129.27 | V2 + V4 |
| 9 (138.33) | V3 | 123.82–136.55 squeezed | 136.55–138.36 | 138.36–143.82 | V3 + V2 |
| 10 (167.42) | V2 + V3 35% | 151.07–165.62 | 165.62–167.43 | 167.43–172.89 | V2 + V3 100% (shared: larger strength) |
| 11 (181.97) | V2 + V3 35% + V1 25% | 167.43–180.20 squeezed | 180.20–182.02 | 182.02–187.48 | V2 + V3 35% + V1 25% (only V1 builds) |
| 12 (211.06) | V4* + V1 100% | 194.74–209.29 | 209.29–211.11 | 211.11–216.56 | V4* + V1 + V2 + V3 35% |

**Most looks drawn at once: 4**, at 116.60–122.00 s and 194.73–216.57 s. The brief expected "around 211 s"; it is the whole build-up into the outro plus its leave, because the slow build's three looks are all in.
- Frames by looks drawn: 435 with 1, 4224 with 2, 1964 with 3, 817 with 4.

## Levels (candidate, from `levels.py`)

- Rendered at 540p, final-tier density, no video written: every frame from build-up start to leave end of each hand-over (5624 frames), plus today's arrangement over the two bars around each landing.
- Mean level is 8-bit over all channels. Near-white means all channels above 240.
- The landings are the same in both arrangements (checked).

| into | landing | mean, bar before → bar after | today's 2-bar mix | worst near-white, build-up start..leave end |
|---|---|---|---|---|
| 2 V4 | 14.80 | 33.3 → 59.6 | 23.2 → 44.2 | 7.66% at 15.85 s |
| 3 V4 | 29.32 | 37.8 → 70.1 | 27.4 → 53.8 | 7.66% at 15.85 s |
| 4 V1 | 43.88 | 59.0 → 76.4 | 40.8 → 50.3 | 3.82% at 29.38 s |
| 5 V3 | 72.97 | 100.0 → 107.3 | 77.8 → 90.7 | 3.97% at 68.55 s |
| 6 V1 + V3 | 87.45 | 110.6 → 107.8 | 83.4 → 82.0 | 1.88% at 87.85 s |
| 7 V4 | 116.60 | 97.0 → 101.9 | 52.4 → 56.7 | 6.88% at 120.45 s |
| 8 V2 | 123.82 | 108.3 → 97.1 | 78.1 → 79.8 | 9.96% at 122.25 s |
| 9 V3 | 138.36 | 85.5 → 97.7 | 66.0 → 62.2 | 1.18% at 124.98 s |
| 10 V2 + V3 | 167.43 | 158.0 → 154.6 | 128.4 → 141.0 | 6.79% at 163.92 s |
| 11 V2 + V3 + V1 | 182.02 | 165.8 → 174.6 | 165.8 → 174.6 | 0.97% at 178.28 s |
| 12 V4 + V1 | 211.11 | 149.2 → 152.3 | 80.5 → 61.1 | 4.50% at 212.02 s |

- Hand-overs 2 and 3 share their worst frame: their windows overlap.
- Hand-over 11 equals today's within 0.1, because only V1 at 25% is new there. After the landing the pictures are the same.

## Speed and memory

- **1080p, 119–121 s (4 looks), 16:9 only:** 301 ms a frame; engine textures 774 MB (4 engines and the mix target); peak RSS 382 MB.
  - The review clips at 720p, both orientations: 128 ms a frame for clip 1 and 190 ms for clip 2.
  - The full 1080p render will take longer than the last one's 24 minutes (193 ms a frame), since 2781 frames now draw 3 or 4 looks. How much longer is not measured.
- **2160p, the same 2 s:** 1222 ms a frame; engine textures 2728 MB; peak RSS 560 MB, plus 211 MB for ffmpeg.
  - Lowest system memory free was 16%. Swap went from 5571 MB to a 6434 MB peak, so about 0.9 GB was pushed to swap.
  - It ran to the end (`perf_2160p.txt`).
  - Extrapolated, not measured: a 4K 9:16 render of the whole song would take well over the 1.5 hours noted before. render.py also always writes the 16:9 file.
- **Engines:** render.py keeps a pool of 2 and makes more while 3–4 looks are drawn, releasing them afterwards. The editor keeps 3, so in the two 4-look windows it makes a fourth engine live. Its speed there is not measured or tuned, as briefed.

## Checks run

- **`proof/run.sh` → `proof/log.txt`:** framemd5 of 540p clips.
  - Today's song.toml with the new code against snapshot 13b's code (scratch copy) at 123.5–128.5, 167.0–168.5, 211.0–212.5 and 224–246 s: all equal.
  - The candidate with the new code against the prototype (`fade/viz`, `TMG_FADE_IN=14.545 TMG_FADE_OUT=5.455`, `swap1bar.toml`, its arrangement = the candidate without the two fades) at 36–37, 42.5–43.5, 45–46, 160–161, 166.5–167.5, 169–170, 205–206 and 212–213 s: all equal. At 118–119 s it differs, as intended (squeezed leave).
  - The prototype was run read-only from its scratch folder (`PYTHONDONTWRITEBYTECODE=1`), writing only into `proof/proto/`.
- **`stateless.txt`:** clip frames against stills in their own processes, 8 of 8 identical.
- **`editor_vs_render.txt`:** `dev/editor_vs_render_fades.py` at 107.5, 115.7, 119.0, 125.5 and 213.0 s, 5 of 5 identical. It also prints each picture's looks and strengths.
- **`test_arrangement.txt`:** 65 checks. The new ones cover:
  - writing order and the round trip through `dumps`;
  - fades kept by assign, hand-over toggle, layer and drag, and split giving its new boundary neither;
  - refusals: a fade on the first stretch, a fade below 0, an unknown field, and no room for `fade_in` or for `fade_out`, after which the arrangement set before stays in place;
  - windows on every hand-over;
  - smoothstep strengths in a build-up and a leave, and both looks at full in a swap;
  - the squeezed leave and build-up, three stretches in one picture, and the shared V3 (larger strength, never below its 35% layer, never added to its own base);
  - the same look with other settings drawn, and no fades giving exactly the old looks;
  - the editor keeping fades through its edits, refusing a no-room edit unsaved, and its strip showing a build-up in the arriving look's colour.
- **Arrangement files:** `viz/song.toml` md5 `a0718431…` before and after. The candidate and `song.toml` were read from frozen copies in scratch.

## Not done

- **The two review clips** have not been watched in motion with sound by anyone. I looked at their contact sheets only.
- **The editor's strip** was checked by a pixel test, not looked at in a window.
- **No full-song render**, as briefed.
