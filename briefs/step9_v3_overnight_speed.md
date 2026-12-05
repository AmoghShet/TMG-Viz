# Step 9: V3 goes back to its overnight speed, without the sudden shifts

Written 2026-12-04 afternoon by the reviewer. For the builder. Small step: about 15 minutes. Do not touch V1, V2 or V4.

## The user's decision

Step 6 removed the sudden shifts and also slowed the shape to the reference's rate. The user found that too still ("too little motion now"), was shown three plain speeds, and chose:

> "lets just go with the overnight speed on v3"

That is clip 1 in `out/review_tests/v3_speed_2026-12-04/`: the overnight V3 with the chord re-arrangements off and nothing else changed.

## What to set (`viz/timeline.toml`, V3 only)

- `[looks.v3.flame] evolve_speed = 0.3` (step 6 had 0.04)
- `[looks.v3.flame] evolve_offset = 30.8947` (step 6 had -11; this value starts the section on the shape the overnight V3 started on, whose phase at 167.5 s was 72.7697)
- `[looks.v3.drive] chord_kick = 0.0` and `drift = 0.25` stay as they are.

Nothing else. The settings file I rendered from is `out/review_tests/v3_speed_2026-12-04/1_original_speed_no_shifts.toml` (step 6 snapshot code).

The cloth-wave test in `out/review_tests/v3_cloth_2026-12-04/` was rejected by the user. Nothing from it goes into `viz/`.

## Proof

Render 167.5-187.5 s at 720p, both orientations, from `viz/`: it must equal `out/review_tests/v3_speed_2026-12-04/1_original_speed_no_shifts_{9x16,16x9}.mp4` on 600 of 600 frames. From now on this is V3's proof, in place of the step 6 one.

`refs/motion_study/shift_check.py` over the whole section at 1080p: no shift above 0.05 (mine at 540p: 0 in 44 s, largest 0.041).

## Deliver

- `out/patches/v3/` main and calmer patches and the whole-section clip re-rendered with the same names (1080p, with sound). Move the step 6 files to `out/patches/v3/superseded_step6/`.
- V1 and V4 proofs. README updated. Report appended to `reports/phase_2c.md`, timestamped NOTES.md entry, snapshot. Do not re-render or re-join the full song. End your turn.
