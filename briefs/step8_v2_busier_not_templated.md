# Step 8: V2 busier, and no scene template

Written 2026-12-04 afternoon by the reviewer, after the user watched the step 7 patch. For the builder. Time box: about 60 minutes. Do not touch V1, V3 or V4.

The rigid crystal model stays. Step 7 fixed the jelly and the user sees that. Two things are wrong, and both are the user's own points. Work on these two only.

## What the user said

> "It's not there yet, but your assessments are still wrong. One, it's not as busy as it used to be. It needs to be more, what do you say, more texture. Like the second section in that video looks good. Like it's almost there, but then my main problem is how robotic it looks. It's like, okay, ease out, ease in, ease out, ease in, stop, ease out, ease in, stop, ease out, ease in, stop, ease out, ease in, stop. It's all happening in such a ... repetitive manner. Like it's almost predictable. It comes across very, very machine-like."

"Your assessments" is aimed at me. The list of what I called still off after step 7 (round glints, pale colour, soft clouds, drawn-looking dashes) is not what bothers the user. **Do not work on that list** unless a change there directly serves the two points below.

## Point 1, the main one: machine-like

### Measured cause (`refs/motion_study/v2_template_check.py`, new; every frame of the step 7 patch)

- All 22 scenes are exactly 1.818 s long.
- In every scene the view's slide speed falls the same way, from 0.019 to 0.001 short-sides per second over about 1 s, and then the view stands still until the cut.
- In every scene the brightness falls the same way, from 1.12 to 0.76 of the scene's own mean.

One template, played 22 times: move in, ease, stop, cut. **The eased settle came from my step 7 brief** ("may start fast and ease to rest"). That sentence was wrong. So was the list of "travelling" scenes.

### What the reference does (re-read; sheets in `out/review_tests/v2_v3_feedback_2026-12-04/`)

Open `ref_v2_after_cut_12.27s_16_frames.jpg`, `ref_v2_after_cut_5.50s_16_frames.jpg` and `ref_v2_after_cut_22.13s_16_frames.jpg` first.

- **Scene lengths are irregular.** In seconds: 1.50, 0.67, 1.17, 2.20, 1.77, 0.33, 0.43, 0.53, 1.93, 1.77, 2.27, 7.60, 2.03, 4.67, 2.07, 2.27, 1.50, 2.13, 2.63, 0.77, 1.53. Mostly about a bar of its music, with a run of three quick cuts, some short scenes and two long holds.
- **Nothing eases.** Inside a scene the view is still (0.01 short-sides per second). The four scenes I listed as travelling each make one jump within the first 0.2–0.6 s after their cut and are still afterwards.
- **The burst after a cut is a run of whole different views.** At 12.37–12.77 s there are 13 frames and 13 different views of the material, bright and dark frames mixed, and then it lands on one view and holds. Behind a lattice (5.60–6.00 s) the grid stays fixed and what is behind it changes on every frame. The bursts differ in length from cut to cut; some cuts have almost none.
- **Brightness inside a scene** goes up and down with the music's pulses, unevenly. It has no shape that repeats per scene.

### What to build

1. **Remove the eased view offset entirely.** Inside a scene the view does not move.
2. **Irregular scene lengths, cut on the song's own pulses.** Mostly around one bar, with runs of two to four quick cuts, some half bars, and at least two long holds of two to four bars within the 40 s. No pattern the eye can learn. The reference's list above is the model for the spread.
3. **The burst after a cut is a run of different whole views**, a new one every frame or two, for a length that differs from cut to cut (none at some cuts, up to about 0.6 s at others), then the scene's own view lands and holds. Each burst frame is itself a rigid view of the material, so no piece ever moves alone. In lattice scenes the grid stays put through the burst.
4. **No light envelope per scene.** Remove the fade that runs from each scene's start. Brightness and glints follow the music only (pulses, bass, the filter sweep), and how many pieces light on a pulse, and how strongly, varies with the pulse.

Frames stay stateless: scene starts, burst lengths and burst views are all functions of time and a seed.

## Point 2: busier, more texture

- The user says the step 7 patch is "not as busy as it used to be" and "needs more texture", and that "the second section in that video looks good, it's almost there". I take that to be the second scene, 1.8–3.6 s of the patch: violet, many small sharp pieces in clusters, soft blobs among them. (I am confirming this reading with the user; if they correct it I will tell you.)
- Bring every scene to at least that scene's density of small sharp pieces and fine texture. The opening scene (0–1.8 s) is far too sparse: a dozen specks on black. It may stay the quietest scene, but it needs texture.
- More pieces, and more fine structure within and between them. Not more blur, not bigger blobs.

## Checks before reporting

- `v2_template_check.py CLIP start1,start2,...` with your real scene starts: the slide-speed column should be flat near zero outside bursts, and the brightness column should not fall the same way in every row.
- By eye, 480 px per frame or larger: the 16 frames after three different cuts, side by side. The three must look different from each other in how long the burst lasts. Then 8 settled frames from three scenes for density, beside the step 7 second scene.
- V1, V3 (step 6) and V4 proofs as before.

## Deliver

- `out/patches/v2/v2_127.5-167.5_{9x16,16x9}.mp4` re-rendered (1080p, with sound). Move the step 7 patches to `out/patches/v2/superseded_step7/`.
- The sheets above in `out/patches/v2/`.
- Do not re-render or re-join the full song.
- Report appended to `reports/phase_2d.md`, timestamped NOTES.md entry, snapshot, README updated. End your turn.
