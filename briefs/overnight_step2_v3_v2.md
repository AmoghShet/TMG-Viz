# Overnight step 2: V3 (silk ribbons) and V2 (bokeh behind bars)

Written 2026-12-04 05:05 IST by the reviewer. For the builder. One turn, two looks, V3 first.

## Ground rules (same as step 1)

- The user is asleep. A complete video by morning matters more than a perfect look. Time box: about 45 minutes per look. When changes flatten out or the box runs out, stop, keep the best round, say what is still off.
- Survey first: cheap contact sheets of a few candidate directions next to reference frames; pick from the sheet; keep the sheets.
- Judge by eye first, on three-column sheets (reference / best earlier state / new render): same times every 0.2 s, plus at least two runs of consecutive frames across a hard change. Write what you see before quoting a number. Numbers are guard rails only.
- 30 fps, stateless frames, both orientations, snapshots, nothing deleted. Do not change V1 or V4; re-run the V1 and V4 on/off proofs once at the end.
- The user browses `out/` directly. Name folders and clips for what they are.
- Taste, in the user's words. Likes: haze; grit; the dithered texture and cross glow; crisp fibres with real rays; reaction to the music with weight on the bass. Dislikes: "bland", "computer generated", "blobby and static", "just wiggling around", "less reactive", "moving a little too fast", "too chaotic, too noisy". No random off-centre events (that is V1 only).
- Where a choice is not decided below or by the reference, build the reference's behaviour, make the choice a setting, and list it in the report.

## V3, silk ribbons. Song section: climax, 167.5–211.5 s

Read: `refs/motion_study/FINDINGS.md` section 4; PLAN.md sections 3, 6.1, 6.8, 8 and the V3 column in section 10; `refs/v3_contact.jpg`, `refs/v3_t03.jpg`, `refs/texture_crops_2x.jpg`. The clip is `~/Downloads/AQOCDv*.mp4` (720×960, portrait, silent). Judge in the 9:16 view.

What V3 is:
- Translucent sheets with a fibre grain that runs along the flow. White blow-out where sheets cross. Azure with pink. Full frame, no black (near-black pixels 0%, mean brightness 0.39, saturation 0.44).
- **A held shape that flashes.** Between flashes the next frame is 98% the same. The shape evolves slowly in place and nothing slides: mid-size detail still the same after 0.2 / 0.5 / 1 / 2 s = 0.96 / 0.82 / 0.59 / 0.30 (`refs/motion_study/V3_reference_coarse.txt`).
- A flash every 5–6 frames without a miss: up in 1–2 frames, down in 2–3. Mean brightness floor 0.28, peaks 0.40–0.66, and the peaks grow through the clip. The crossing blows out to white on the flash.

For our song:
- Flashes land on the song's pulses (the pulse list), every pulse, with strength following the pulse and the bass. Flash peaks grow towards the end of the section.
- A new ribbon arrangement on each chord change (`chord_t` in the features), morphing over a few frames. Between changes the shape holds and evolves slowly, as in the reference.
- The danger with this look is smooth computer-made silk. The fibre grain, stipple, dither and film stage have to carry it. If it reads as a clean gradient, it has failed, whatever the numbers say.
- One alternative patch, settings only: a calmer version with flash depth about half.

Deliver:
- Patches, with sound, 1080p, both orientations, in `out/patches/v3/`: `v3_167.5-187.5` (main) and `v3_calmer_167.5-187.5`.
- The three-column sheet beside them. Report `reports/phase_2c.md`. Timestamped NOTES.md entry.

## V2, bokeh behind bars. Song section: breakdown, 127.5–167.5 s

Read: `refs/motion_study/FINDINGS.md` section 3; PLAN.md sections 3, 6.2, 6.4, 6.8, 8 and the V2 column in section 10; `refs/v2_contact.jpg`, `refs/v2_t10.jpg`, `refs/v2_t26.jpg`. The clip is `~/Downloads/AQPuWU*.mp4` (1276×718, landscape, has audio). Judge in the 16:9 view.

What V2 is:
- Glitter at many depths. Out-of-focus pieces are soft discs; in-focus pieces are small irregular squiggles, not round dots. Soft dark vertical bars in front (fixed), plus one horizontal band. Thin hairline streaks.
- About 20 separate scenes cut together, one roughly every 2 s (a bar of its music), each with its own layout and colour: bars with sparkle behind, an open bokeh field, or a frame mirrored top to bottom.
- After each cut the picture churns and settles over about 1.2 s. Nothing travels across the frame.
- The whole frame's exposure flutters every 5–9 frames, deeply. It is sharpest when dark and quiet (tiny sharp specks on black) and soft and bloomed when loud.
- Coarse numbers: `refs/motion_study/V2_reference_coarse.txt`.

For our song:
- It starts as V2 starts: a few sharp specks on black, pulsing. As the filter sweep opens (the song's brightness feature rises) it fills, brightens and softens.
- Scene changes on bar lines. Bars per scene is a setting; default 1 (a bar is 1.818 s at 132 BPM). Churn and settle after each change.
- Exposure flutter on the song's pulses, with weight on the bass.
- Colour, decided for tonight by the reviewer because the brief says "cold, electronic": the main patch uses the cold end of the reference only (violet, magenta, blue, teal), one colour per scene. One alternative patch, palette only, uses the reference's own sequence including its warm scenes (red-orange, yellow-olive, green).
- This look needs the glitter system. If the time box runs out with something rough, keep it and say so.

Deliver:
- Patches, with sound, 1080p, both orientations, in `out/patches/v2/`: `v2_127.5-167.5` (main, the whole breakdown, because its arc from specks to full matters) and `v2_warm_127.5-167.5`.
- The three-column sheet beside them. Report `reports/phase_2d.md`. Timestamped NOTES.md entry.

Then end your turn.
