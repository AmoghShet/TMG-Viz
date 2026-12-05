# Overnight step 4: the 1080p render of the whole song, and the patches

Written 2026-12-04 05:10 IST by the reviewer. For the builder.

## Render

- The whole song, 1080p, 30 fps, both orientations, with the song's audio: `out/full/TMG_full_1080p30_16x9.mp4` and `out/full/TMG_full_1080p30_9x16.mp4`.
- Render in chunks per section and join them, so an interruption costs one chunk. Keep the chunks until the joined file is verified.
- One render at a time; this machine has 8 GB of memory. Do not run the live window or any other render alongside.

## Verify before reporting

- 7,440 frames, 248.0 s, audio present and in sync (check a known hard change against its time in the song at the start, middle and end).
- No black or broken frames outside the song's own dropouts and the final fade: scan every frame's mean brightness and list any run of black that is not at 0:14, 0:28, 1:59.5–2:03.3 or after 4:05.
- Joins: the frames either side of each chunk boundary are consecutive, with no repeat and no gap.
- A contact sheet of the final file, one frame every 2 s, both orientations: `out/full/TMG_full_contact_every_2s_*.jpg`.

## Patches (1080p, with sound, both orientations), all under `out/patches/`

- `v1/`: 44–64 s with the centre flare on, and the same with it off.
- `v4/`: from step 1 (bass off and on, 0–20 s).
- `v3/`, `v2/`: from step 2 (main and alternative).
- Re-render any patch whose look changed since it was made. Put one line per file in `out/patches/README.txt` saying what it is.

## Report

`reports/phase_6.md`: file list with sizes and durations, render times, the verification results, and anything that is rough. Timestamped NOTES.md entry. Final snapshot. Then end your turn.
