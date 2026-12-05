# Overnight step 3: the whole song on one timeline, and a 540p preview

Written 2026-12-04 05:10 IST by the reviewer. For the builder. Time box: about 45 minutes.

## What to build

The engine renders one look at a time (`[look] active`). The song needs a timeline: which look plays in which section, and how one hands over to the next. Keep it simple and robust; this is a first full pass for the user to react to, not the final edit.

Placements (PLAN.md section 8; section starts are already in `timeline.toml`):

| Time | Section | Look |
|---|---|---|
| 0:00–0:44 | Intro | V4 (r04, bass layer on) |
| 0:44–1:27.5 | A | V1 (centre flare on) |
| 1:27.5–2:07.5 | Lift | V1, denser and with bigger kicks; V4's big burst fires on the noise burst at 2:04–2:08 |
| 2:07.5–2:47.5 | Breakdown | V2 (cold palette) |
| 2:47.5–3:31.5 | Climax | V3 |
| 3:31.5–4:08 | Outro | V4, slowing and thinning to black by 4:05 |

Hand-overs:
- Where the audio itself drops out (0:14 and 0:28 in the intro, the short gaps at 1:59.5–2:03.3), the picture goes to black for the gap. Hard, no fade.
- At a section change with no dropout, the two looks cross over about half a second to a second, landing on the first pulse of the new section. Rendering both looks during the cross and mixing their light is enough. No clever morphs tonight.
- Nothing random. Frames stay stateless: any frame of the song can be rendered on its own and comes out the same.

Known from step 2, to handle here: the first second of the breakdown (127.5–128.5 s) came out bright and full in the V2 patch, because the song's brightness is still high from the noise burst. The breakdown has to open on the few sharp specks on black.

V3 and V2 are rough and will get an improvement round after the first full render (step 5). Do not spend this step's time on their look.

Per-section changes inside a look (denser V1 in the lift, thinning V4 in the outro) are settings on the section, not new looks.

The `[look] active` route must keep working for single-look patches, and the V1 and V4 on/off proofs must still pass.

## Deliver

- `out/full/preview_540p_16x9.mp4` and `out/full/preview_540p_9x16.mp4`: the whole 4:08 with sound.
- `out/full/preview_contact_every_2s.jpg` (both orientations), and for each section change a strip of consecutive frames across it.
- The time one 1080p frame takes per look, and your estimate for the whole song at 1080p in both orientations.
- Report `reports/phase_5.md`: what you built, what you see on the contact sheet section by section, what is rough, and every choice you made that the user may want to change. Timestamped NOTES.md entry. Snapshot.

Then end your turn. Do not start the 1080p render.
