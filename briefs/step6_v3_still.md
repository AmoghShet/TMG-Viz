# Step 6: V3 must never suddenly re-arrange itself

Written 2026-12-04 afternoon by the reviewer, after the user watched the overnight render. For the builder. Small step: about 20 minutes. V1 and V4 are approved by the user ("V1 and V4 look wonderful"); do not touch them.

## What the user said

> "V3, the whole point of it is supposed to be calm and very static, like it's very slow moving with very minimal large movements. That's also how the reference worked. But in this version, it's like it has that and it suddenly shifts. That needs fixing."

## What I measured (every frame, `refs/motion_study/shift_check.py`)

| | V3 reference | Ours, step 5 patch | Ours, step 2 patch |
|---|---|---|---|
| Sudden re-arrangements of the shape | none in 6.7 s | 4 in 20 s | not counted |
| Big shapes still the same after 1 s / 2 s | 0.98 / 0.94 | 0.83 / 0.53 | 0.96 / 0.85 |
| Mid-size detail still the same after 1 s / 2 s | 0.59 / 0.30 | 0.42 / 0.02 | 0.70 / 0.32 |

- The four re-arrangements are at 171.40, 178.33, 182.03 and 185.90 s. Each takes 4–5 frames and changes the big shapes by 0.25–0.47 from one frame to the next. They are the chord changes (`[looks.v3.drive] chord_kick = 1.2`). See `out/review_tests/v2_v3_feedback_2026-12-04/ours_v3_shift_at_178.3s_12_frames.jpg`.
- The reference's largest change from one frame to the next is 0.06, and that frame is a flash (brightness 0.34 to 0.65), not a move.
- Between the jumps ours also evolves too fast, and the fibres are all redrawn within about 2.4 s (`[looks.v3.ribbon] life = 0.6` at drift 0.25), so mid-size detail is gone after 2 s.

## What to do

1. **No re-arrangement on chord changes, or on anything else.** The shape is one continuous, slow evolution from 167.5 to 211.5 s. No jumps, no cuts.
2. **Slow the evolution to the reference's rate.** The big shapes should be nearly the same picture 2 s later; fibres should hold their place about as long as the reference's detail does. The shape must still be evolving, not frozen: over the 44 s it ends somewhere else, but you never see it move in a hurry.
3. **Flashes stay exactly as they are.** The user did not object to them, and the reference flashes five times a second. Same for colour, the fibre look and the composition. This step changes how the shape moves and nothing else.

Frames stay stateless.

## Checks before reporting

- `shift_check.py` over the whole section (167.5–211.5 s, both patches): no shift above 0.06 that is not a flash frame. Guard rails, not goals: big shapes after 2 s at least 0.9; mid-size detail near 0.6 after 1 s and 0.3 after 2 s.
- By eye: a sheet of every third frame across 10 s somewhere in the section, beside the reference's `refs/motion_study/v3/overview_every_2_frames.jpg`. It should read as a held shape that flashes.
- V1 and V4 proofs as before.

## Deliver

- Patches re-rendered with the same names (`out/patches/v3/`, main and calmer, both orientations, 1080p, with sound). Move the current ones to `out/patches/v3/superseded_step5/`.
- The whole V3 section as one clip per orientation, 1080p with sound: `out/patches/v3/v3_whole_section_167.5-211.5_{9x16,16x9}.mp4` (the user judges stillness over the full length).
- Do not re-render or re-join the full song. The section order is about to change.
- Report appended to `reports/phase_2c.md`, timestamped NOTES.md entry, snapshot. End your turn. Step 7 (V2) follows; its brief is `briefs/step7_v2_crystal.md`, do not start it until I say.
