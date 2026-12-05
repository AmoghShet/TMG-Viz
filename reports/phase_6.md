# Phase 6 report (overnight step 4): the 1080p render of the whole song, and the patches

**Written:** 2026-12-04 07:00 IST · **Builder session** · Brief: `briefs/overnight_step4_final_render.md`, plus the reviewer's two additions (regenerate every patch's settings file; render one thing at a time and keep the chunks).

## Status

- **The whole song is rendered at 1080p30, both orientations, with the song's audio.** It is verified: 7440 frames, 248.000 s, audio in sync, joins exact, and black only at the song's dropouts and in the outro fade.
- **Every patch's settings file loads and reproduces its clip** with the code in `snapshots/20261204_0655_full_1080p_render`. The final snapshot, it holds the code used for all of this step.
- No look or timeline change was made before this render.

## Files

| File | Size | Duration |
|---|---|---|
| `out/full/TMG_full_1080p30_16x9.mp4` | 1.27 GB | 248.000 s |
| `out/full/TMG_full_1080p30_9x16.mp4` | 1.27 GB | 248.000 s |
| `out/full/TMG_full_contact_every_2s_16x9.jpg`, `_9x16.jpg` | | one frame every 2 s |
| `out/full/chunks_1080p/` (kept for step 5) | 14 files, 1.9 GB per orientation | the seven section chunks |
| `out/patches/` (see `out/patches/README.txt`) | 16 clips, 99–198 MB each | 20 s (V1, V3, V4), 40 s (V2) |

- **Format:** HEVC Main10 (`hvc1`, bt709 tags) and ALAC 44.1 kHz.
- **Chunks:**
  - 01_intro_v4 0–44 s
  - 02_a_v1 44–87.5
  - 03_lift_v1 87.5–124
  - 04_noise_burst_v4 124–127.5
  - 05_breakdown_v2 127.5–167.5
  - 06_climax_v3 167.5–211.5
  - 07_outro_v4 211.5–248
- **Joining:** the chunks' video is concatenated without re-encoding, and the song's audio is muxed once over the whole length. So there are no audio seams at the joins, and step 5 can swap the breakdown and climax chunks and re-join in seconds (`viz/dev/full_1080p.sh` skips chunks that already exist).

**Patches:**
- `v1/`: 44–64 s with the centre flare on, and with it off (new).
- `v2/`: main (cold colours) and warm, 127.5–167.5 s. Re-rendered, because the opening fix from step 3 changed the look. The step 2 versions are kept in `v2/superseded_step2_bright_opening/`.
- `v3/`: main and calmer, unchanged.
- `v4/`: r04 with the bass layer off and on, unchanged.
- The settings files for all patches are regenerated.

## Render times

All runs were one at a time; nothing else ran alongside.

| Chunk | Frames | Time | ms per frame (render + two encodes) |
|---|---|---|---|
| 01 intro (V4) | 1320 | 164.6 s | 125 |
| 02 A (V1) | 1305 | 221.8 s | 170 |
| 03 lift (V1) | 1095 | 186.3 s | 170 |
| 04 noise burst (V4) | 105 | 14.9 s | 142 |
| 05 breakdown (V2) | 1200 | 116.0 s | 97 |
| 06 climax (V3) | 1320 | 215.3 s | 163 |
| 07 outro (V4) | 1095 | 161.5 s | 148 |
| **Whole song** | **7440** | **18.4 min** (06:15–06:33), joins included | |

- **Peak memory:** 438 MB for the render process and 121 MB for each ffmpeg; 379 MB of GPU textures (two section engines alive).
- **Patches:** about 1 to 1.5 minutes each, 13 minutes for all eight.

## Verification (`out/full/verify_1080p.txt`, `viz/dev/verify_full.py`)

- **Frame count and duration:** both files have 7440 frames at 30/1 fps and 248.000 s. The audio is ALAC 44.1 kHz, 248.000 s.
- **Joins:** every frame of each joined file equals the chunks in order (frame checksums). Each chunk has exactly its expected frame count (1320, 1305, 1095, 105, 1200, 1320, 1095). There is no repeat and no gap at any boundary, in either orientation.
- **Audio sync:** the final file's audio against the song file at 10 s, 125 s and 240 s has a best lag of 0 samples at all three. Picture against sound at known hard changes:
  - the picture goes black at 14.067 s, on the song's dropout at 14.07 s;
  - at 2:03.16 it goes black at 123.167 s;
  - the hard cut into the breakdown falls between frames 3824 and 3825 (127.47 / 127.50 s), right after the song's brightness drops at the end of the noise burst.
- **Black runs:** every frame was scanned (mean brightness below 0.012), with the same result in both orientations:

| Black run | Where in the song |
|---|---|
| 14.07–14.60 s | the 0:14 dropout |
| 22.70–22.77, 24.50–24.57 s | the short gate gaps at 0:22.7 and 0:24.5 |
| 28.07–28.23, 28.57–29.13 s | the 0:28 dropout |
| 119.53–119.60, 121.13–121.20, 121.33–121.43, 123.17–123.27 s | the gaps at 1:59.5–2:03.3 |
| 240.80–241.03, 241.17–242.07, 242.23–248.00 s | the outro fade |

- **No black or broken frames anywhere else.** The gaps at 0:22.7 and 0:24.5 are short dropouts in the song itself (each about 0.07 s). The outro reaches black from 4:00.8, before 4:05, because the fade (225–245 s) multiplies an already dim V4. The song's own silence from 4:04.1 then keeps it black to the end.
- **Contact sheets:** one frame every 2 s in both orientations.
  - The intro is V4, with black at 0:28.
  - A and the lift are V1's haze with flares.
  - The noise-burst burst comes at 2:04.9.
  - The breakdown opens on specks and fills to bokeh.
  - The climax is V3's blue sheets.
  - The outro is V4 thinning to black.

## What is rough

These go to the user as they are, as instructed:
1. **The lift reads like A.**
2. **The late breakdown scenes** are very bright and pale grey.
3. **V4 is sideways in the 16:9 file.** This is the rotation rule: the 9:16 view is the master turned.
4. **V3 and V2 are rough looks** (reports `phase_2c.md` and `phase_2d.md`). Their improvement round is step 5.
5. **The outro is black from 4:00.8**, about 4 s earlier than the brief's 4:05. The fade length is a setting (`fade = [225.0, 245.0]` on the outro section).
6. **The files are large,** 1.27 GB each, because the export bitrate is high (set in `[export]`). The PLAN's platform tests (phase 6 proper) would decide the delivery bitrate.
