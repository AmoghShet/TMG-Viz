# Overnight step 5: one improvement round each for V3 and V2, after the first full render exists

Written 2026-12-04 05:45 IST by the reviewer, from reading the step 2 sheets. For the builder. Time box: about 30 minutes per look. The first full render stays as the fallback; nothing of it is deleted.

Rule for this round: a change is kept only if the three-column sheet (reference / step 2 state / new) looks closer by eye. If a look is no better when its box runs out, keep the step 2 state and say so.

## V3, ranked by what I see on `out/patches/v3/v3_reference_vs_r02_vs_r03_sheet.jpg`

1. **No fibre grain.** Ours is soft haze in sheets. V3's ribbons are made of visible fibres running along the flow. The sheets need to be drawn from fibres (short strings along the local direction, as V4's are), with far less blur. This is the main thing; without it the look reads as a soft computer-made gradient.
2. **Mirror symmetry.** The frames at 10.7–11.0 s of the patch are the same left and right (it reads as a kaleidoscope). V3 has no mirroring. Remove it.
3. **Colour and light.** V3 is bright azure going to white, with a pink underside. Ours is dark, saturated blue-violet (mean brightness 0.27 against 0.39; saturation 0.72 against 0.44). On a flash, V3's crossing is white across a broad area (about a fifth of the frame is flat bright); ours only lifts.
4. **Composition.** V3 is two broad ribbons crossing on a diagonal, with dark corners. Ours is a near-vertical sheet with soft blobs beside it (the pink swirl at 4.4–4.8 s is a blob).

## V2, ranked by what I see on the contact sheets and the three-column sheet in `out/patches/v2/`

1. **Four-point stars on the specks.** They are still on every speck in the sparse scenes of the main patch (roughly 129–141 s), although the report says the streaks are off. Find where they come from and remove them. In-focus pieces are small irregular shards, not stars.
2. **An even field of same-sized discs.** V2 is uneven: a few very large, very soft out-of-focus blooms, many small ones, large empty dark areas, a few pieces far brighter than the rest, and highlights that blow out where blooms overlap. Vary size and brightness far more widely and leave parts of the frame empty.
3. **Bars.** They must read in every bar scene: bold, dark, soft-edged columns in front of a bright bloomed background.
4. **Colour.** The cold patch reads mauve-pink and grey-white. It should read as V2's blue, violet and magenta scenes, clearly different from scene to scene.
5. **Flutter.** Deeper (0.57 against V2's 0.71), going to black between pulses early in the section.

## Then

- Re-render the two patches per look (same names; move the step 2 patches into a `superseded_step2/` folder beside them).
- Re-render only the breakdown and climax chunks of the full song at 1080p, both orientations, and join a second full file: `out/full/TMG_full_1080p30_16x9_v2.mp4` and `_9x16_v2.mp4`. Keep the first full files. Run the same verification as step 4 on the new files.
- V1 and V4 proofs once more. Reports appended to `reports/phase_2c.md` and `reports/phase_2d.md`. Timestamped NOTES.md entry. Snapshot. End your turn.
