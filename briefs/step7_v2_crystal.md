# Step 7: V2 is a rigid crystal material with light moving over it, not dots that wobble

Written 2026-12-04 afternoon by the reviewer, after the user watched the overnight render. For the builder. This replaces how V2's flakes are modelled. Time box: about 75 minutes. V1 and V4 are approved; do not touch them.

**The earlier V2 briefs were wrong about the material, and that is my mistake, not yours.** I described the reference as "bokeh rain" and then as "glitter flakes that churn and settle after a cut". Read at full size it is neither. Forget both descriptions and work from this one and from the sheets named below.

## What the user said

> "V2 is the most egregious. For the record, I like the cold variant of it more. But then this suffers from the same colloidal sort of issue. The idea behind the original V2 reference video is it's supposed to look like lattices or raindrops, like you're moving the camera through like diamonds or glass or quartz or whatever, and it's supposed to look organic. So even when you have those sudden bursts of movement, there's still some sort of light or flashing that's happening. What's happening in your preview of it is it feels very jelly like boing. Look at the first few seconds."

"Colloidal" is the user's word for separate blobs jiggling in place. They used it against early V1 as well.

## What the reference is (sheets in `out/review_tests/v2_v3_feedback_2026-12-04/`, all consecutive frames)

Look at these before writing code: `ref_v2_0.30s_12_frames_large.jpg`, `ref_v2_1.50s_8_frames_large.jpg`, `ref_v2_10.00s_8_frames_large.jpg`, `ref_v2_16.00s_8_frames_large.jpg`, `ref_v2_26.00s_8_frames_large.jpg`, `ref_v2_33.50s_8_frames_large.jpg`.

1. **A rigid material.** Macro footage of something crystalline: angular shards, needles, wedges and scratches, sharp where they are in focus, and soft irregular blobs in front of and behind the focal plane. Inside a scene, every piece stays where it is from frame to frame (the same shard in the same place through 10.00–10.23 s and 16.00–16.23 s). Nothing has motion of its own.
2. **Light is what moves.** From frame to frame, different facets catch the light: a glint appears on one piece for one to three frames and dies, then another piece glints somewhere else. The whole frame also brightens and dims (the flutter already measured, 5–9 frames apart), a smooth veil of glare washes in from one side on the bright frames, and the picture goes softer when it is bright.
3. **Bursts after a cut.** For about 0.6 s after a cut, each frame shows a different set of lit facets and consecutive frames do not match as slid copies (match peak 0.13, against 0.5 once settled). It then calms over about 1.2 s. This is the "sudden bursts of movement" with "light or flashing" in the user's words. It is the whole view and its light changing together, never the pieces shaking separately.
4. **The camera** (`refs/motion_study/v2_camera.py`, results in `refs/motion_study/v2/camera.npz`). Most scenes are held: net slide under 0.05 short-sides over the scene. Four scenes travel 0.13–0.38 short-sides (starting 3.33, 8.60, 24.20 and 30.93 s), which is about 0.05–0.17 short-sides per second. Depth is strong: sharp and soft layers overlap everywhere, which is what makes it read as moving through the material.
5. **Lattices.** Some scenes have a dark grid in front, fixed to the frame for the whole scene: wide and narrow vertical bars and a wide horizontal band with thin lines beside it (0–1.5 s: one wide bar and one band make four panes; 26.0 s: a full grid). Behind the grid the sparkle is dense and bloomed.
6. **Streaks ("raindrops").** Fine vertical lines run through many scenes, like rain run-off on glass (inside the panes at 0.3 s; across the whole frame at 33.5 s). They hold still.

## What ours does instead (`viz/shaders/glitter.vert`, sheets `ours_v2_0.00s_12_frames_large.jpg`, `ours_v2_first_2s_every_frame_16x9.jpg`)

- Lines 58–60: after every cut, every flake is thrown to a new random offset on every frame (`churn` 0.05 of the frame height, dying over `settle` 0.5 s). The dots shake about their rest places and settle. This is the jelly. It happens every bar.
- Line 53: every disc's radius follows one curve, so all discs swell and shrink in step (and inflate together during `open`).
- Line 70: twinkle is a smooth sine per flake, so the dots pulse softly; nothing glints.
- Every flake is a round dot with the same profile. No shards.
- The veil (lines 55–57) draws rectangles of fine speckle fog that blink with the pulses.
- The horizontal band is off (`band_dark = 0.0`), so there is no lattice; there are no streaks.

## What to build, in rank order

1. **A rigid field in depth, one view per scene.** A scene lays its pieces out once, in three dimensions. Remove the per-flake churn entirely. Any movement is the view's: one camera position per scene, a function of the scene's age only, so near pieces pass faster than far ones. After a cut the view may start fast and ease to rest or to a slow travel (reference rates above). No overshoot, no spring, no oscillation of anything, ever.
2. **Glints from facets.** Each piece has its own facing. It lights only when the light's direction lines up with it, and the light's direction moves: slowly all the time and with a step on each pulse. On a pulse a different set of pieces lights while every piece stays put. A glint rises in a frame or two and dies over a few. This replaces the sine twinkle and carries the burst after a cut.
3. **Shards, not dots.** In focus: angular, elongated, irregular pieces, each with its own angle and length, sizes spread widely with a few large ones. Out of focus: soft blobs whose softness comes from their depth. Sizes must not all scale in step with one curve; softness may follow the slow filter sweep, never the pulses.
4. **Lattice and streaks.** Grid scenes get vertical bars and a horizontal band, fixed to the frame for the whole scene, dark and soft-edged. Fine vertical streaks that hold still. Remove the speckle-fog veil; behind a lattice the reference is dense bloomed sparkle and smooth glare.
5. **Glare.** A smooth wash of light from one side on the brightest frames.

## What stays

- Cold colours (the user's choice). The warm variant is dropped: no warm patch.
- One scene per bar, the breakdown opening on a few sharp specks at 127.5 s, the exposure flutter on the pulses, the bass layer, no star glints.
- Stateless frames. One render at a time (8 GB machine).

## Checks before reporting

By eye, on sheets at 480 px per frame or larger, reference above ours:
- the first 12 frames after a cut;
- 8 consecutive settled frames;
- every frame of the first 4 s of the section (the user pointed at the opening).

Ask of each: does any piece move on its own? Does anything swell and shrink like a spring? If yes, it is not done.

Guard rails, not goals: once settled, the next frame keeps the same pieces in the same places (reference: 89–95% similar); fast brightness swing near 0.71 of the average; mid-size detail still the same after 0.2 s near 0.55.

V1 and V4 proofs as before.

## Deliver

- `out/patches/v2/v2_127.5-167.5_{9x16,16x9}.mp4` re-rendered (1080p, with sound), settings file beside it. Move the current patches, warm ones included, to `out/patches/v2/superseded_step5/`.
- The comparison sheets above, in `out/patches/v2/`.
- Do not re-render or re-join the full song. The section order is about to change.
- Report appended to `reports/phase_2d.md` saying plainly what is still off, timestamped NOTES.md entry, snapshot, README updated. End your turn.
