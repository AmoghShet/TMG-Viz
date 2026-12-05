# Step 10: put the accepted V2 into viz/

Written 2026-12-04 15:50 IST by the reviewer. For the builder. Time box: about 30 minutes. Do not touch V1, V3 or V4.

## Decision

The user rejected step 8 ("the older version was better ... random sparkly bits ... no motion of the camera at all"). I then made two rounds myself on a copy of the step 7 snapshot. The user chose **clip 1**:

`out/review_tests/v2_camera_2026-12-04/1_slower_wandering_path_{16x9,9x16}.mp4`

That clip is the V2 look. With it the user says all four looks are there. The step 8 brief was my mistake, not yours.

## What clip 1 is

Step 7's crystal model (`snapshots/20261204_1432_step7_V2_crystal`) with these changes and nothing else. Material, pieces, blur, colour, lattice, streaks, glints and glare are step 7's.

1. Scene lengths uneven, cut on the song's pulses (`schedule()`: bar / half / long).
2. Every scene has its own camera move and none comes to rest: its own ease out of the cut, into a travel at its own speed.
3. The travel's heading wanders and its pace rises and falls (`turn`, `pace`, `wander_rate`), and only the fast scenes are slowed (`travel_soften`, `settle_soften`).
4. Light after a cut differs per cut; half the cuts have none.
5. `fill_min` 0.10.

Files, all in `out/review_tests/v2_camera_2026-12-04/`:
- `params_with_changes.py`: the whole `params.py` that made the clip.
- `params_changes_against_step7.diff`: the same as a diff against the step 7 snapshot.
- `1_slower_wandering_path.toml`: the settings that made the clip. Its `[looks.v2.*]` tables are the V2 settings.

## What to do

1. **V2 in `viz/` becomes exactly clip 1.** Remove everything step 8 added for V2: the view bursts (`uView` and its schedule), grit, the quick kind, per-pulse glint width, and their settings. Shaders go back to step 7's for V2. Keep the V3 state of step 9 as it is.
2. **Remove the stepped camera.** My `params_with_changes.py` has a `step_frames` setting (clip 2 used it). The user chose clip 1, where it is `[1, 1]`, so the mechanism is unused: delete the code and the key. One way only.
3. Tidy my code to the project's standard if you need to, as long as the frames do not change.

Frames stay stateless.

## Proof

- New `viz/dev/v2_proof.sh`: render 127.5–167.5 from `viz/` at 1080p, both orientations, and compare with clip 1 frame for frame. It must match on 1,200 of 1,200. If it does not, find out why before changing anything else; do not tune to get close.
- V1, V3 (`viz/dev/v3_proof.sh`) and V4 proofs as before.

## Deliver

- `out/patches/v2/v2_127.5-167.5_{9x16,16x9}.mp4` and its settings file = the proven render. Move the step 8 patch and its sheets to `out/patches/v2/superseded_step8/`.
- Do **not** re-render or re-join the full song. The user is about to re-assign looks to sections.
- Report appended to `reports/phase_2d.md`, timestamped NOTES.md entry (append only), snapshot, README updated if there is one. End your turn.
