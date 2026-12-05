# Phase 7 report (step 11): the section editor

**Written:** 2026-12-04 16:31 IST · **Builder session** · Brief: `briefs/step11_section_editor.md`. No look and no look's settings were changed, and the song was not re-arranged.

## Status

The editor works. It plays the whole song as arranged, with a strip under the picture where every stretch's look can be set, split, joined, moved and switched between cut and mix. Every edit is saved at once to the arrangement file, which render.py also reads.
- **Same picture as render.py:** at the same size and points per pixel, the editor's picture equals render.py's inside a stretch, inside a mix zone and inside the fade.
- **Nothing moved:** with the untouched arrangement, the timeline's frames equal the code before this step on every frame of all four checked windows.
- **One open point:** at the settings' live tier (1280×720) a mix zone takes about 42 ms per frame, over the 33.3 ms budget. The editor therefore plays at 960×540 by default (see Performance), which is the tier the brief describes.

**The one command** (from the project folder):

```
.venv/bin/python viz/editor.py
```

The key list is in `viz/editor.py`'s docstring and on the strip's bottom line.

## What changed

**The arrangement file, `viz/song.toml`** (new):
- It holds today's arrangement exactly: seven stretches with their `crossover` and `set` values, and each old comment kept as a `note`.
- The fade to black is now one song-level line, `fade = [225.0, 245.0]`, applied to whatever is showing. Splitting the last stretch no longer un-fades its second half.
- `timeline.toml` lost its `[[timeline]]` block and gained `files.arrangement = "viz/song.toml"`.
- A settings file that still has `[[timeline]]` is refused (`params.load_settings`).
- render.py and the full-song scripts (which derive their settings from `timeline.toml`) read the same file.

**`viz/arrangement.py`** (new):
- Loading, checking and writing the file (no new dependency). It writes the whole file through a temporary file, and refuses to save anything that does not read back identically.
- The edit operations as pure functions: assign, split, join, move a boundary, toggle the hand-over.
- `History`, which handles undo and redo and saves on every change.

**`viz/timeline.py`** (rewritten):
- **The mix runs on the GPU** (`shaders/mix.frag`). It rounds every multiply and add to half precision, exactly like the float16 numpy mix it replaces. That makes it bit-identical, so render.py and the editor share one path.
- **Engines:** a small pool, reconfigured for whichever stretch needs one. Reconfiguring takes about 1 ms; creating an engine takes about 40 ms.
- **Settings:** each stretch's Params are cached per look and `set`, so splits and look changes don't wait (a Params takes about 250 ms to build).
- **The editor's two helpers:** `prepare(t)` gets an engine ready for what shows 2 s ahead, and `warm()` draws each look once on every pool engine at launch.

**`viz/editor.py`** (new):
- **The window:** the live window built around the arrangement.
  - The picture is on top; `V` flips it to 9:16.
  - The strip below is 90 points tall and shows: one block per stretch, coloured and labelled V1–V4; the song's loudness curve behind the blocks; boundary lines; light bands where a hand-over mixes; a yellow dot on stretches with their own settings; the fade as a darkening at the end; the structure marks with their names; an m:ss ruler; the playhead; and one line of key help.
  - The title bar shows the time, the look and stretch under the playhead, the play state, the frame rate, the view and the last message.
- **Drawing:** the strip is drawn with PIL (already a dependency) into a texture whenever the arrangement or window size changes. The playhead is drawn by the present pass. Fonts come from the system's Helvetica.
- **Editing** works as the brief's table says.
  - Splits and drags snap to the song's hits (the onset hits, 992 of them, the densest pulse list) and to the structure marks; holding Option places freely.
  - A new boundary gets a 0.6 s mix.
  - Changing a stretch's look drops its `set`, with a message in the title bar and terminal, and undo brings it back. Assigning the look a stretch already has does nothing.
  - Every edit is written to `viz/song.toml` at once. A drag is saved on release, as one undo step.
  - At launch the file is copied to `out/arrangements/song_<timestamp>.toml`. No real launch has happened yet, so that folder does not exist yet.
- **Not in this mode:** the `C` and `B` toggles and the 1–9 section jumps. `viz/live.py`, the single-look window, stays as it was.
- **Without a person:**
  - `--screenshot PATH --start T [--script "split; assign 2"] [--refine]` saves the window's picture. Edits made this way are never saved.
  - `--benchmark [--height H]` plays the whole song without sound and times it.
- **New setting:** `[live] editor_height = 540`, the editor's picture height. The live tier (`quality.live`, 1280×720) is unchanged for live.py; the editor uses the live tier's 0.5 points per pixel.

## Checks

**Nothing moved** (`out/editor/proof_timeline/proof.txt`):
- The old code (`snapshots/20261204_1604_step10_V2_accepted_camera`, its own `[[timeline]]`) against the new code and `song.toml`, at 960×540, compared by the checksum of every decoded frame.
- Results, new = old:
  - 123.5–128.5 s (two hand-overs): 150/150 frames;
  - 167.0–168.5 s (a mix): 45/45;
  - 211.0–212.5 s (a mix): 45/45;
  - 224–246 s (the fade): 660/660.

**The editor's picture is render.py's** (`out/editor/editor_vs_render.txt`, `viz/dev/editor_vs_render.py`):
- The editor plays up to each time, so its engines carry whatever came before. render.py renders the same frame from scratch. Both use 960×540 at 0.5 points per pixel.
- All three cases are identical: inside a stretch (frame 3000, V1), inside the V2 → V3 mix zone (frame 5016, two looks) and inside the fade (frame 7050).

**Edit operations** (`viz/dev/test_arrangement.py`, `out/editor/test_arrangement.txt`): 19/19 checks pass on a temporary copy, with the file on disk compared to memory after each step.
- Covered:
  - assigning a look, and assigning the look a stretch already has (nothing changes);
  - assigning a stretch with `set`: it is dropped, restored by undo and dropped again by redo;
  - a snapped split and a free split;
  - a snapped drag and a free drag, plus drags that try to pass their neighbours;
  - joining two stretches;
  - the hand-over toggled both ways;
  - undo everything (the file is byte-identical to the original), then redo everything;
  - three refusals.
- The real `viz/song.toml` was untouched.

**In the real window:** a scripted run with saving off sent every key: 2, S, X twice, cmd+Z, shift+cmd+Z, up, down, right, left, backspace, V twice and space twice. A drag with snap and with Option, and a click to seek, were driven through the mouse handlers. All behaved as specified, and `song.toml`'s checksum was unchanged.

### Performance

Whole song, 7440 frames, played frame by frame with no vsync. Each frame includes rendering, mixing and presenting to a 1920×1260 framebuffer.
- 960×540: `out/editor/benchmark_540.txt` (the editor's default).
- 1280×720: `out/editor/benchmark.txt`.

| | 960×540, median / p95 | over 33.3 ms | 1280×720, median / p95 | over 33.3 ms |
|---|---|---|---|---|
| All frames | 15.6 / 21.1 ms | 0.0% (3 frames) | 21.5 / 32.9 ms | 4.7% |
| One look | 15.6 / 20.0 ms | 0.0% | 21.5 / 30.6 ms | 3.7% |
| Inside mix zones (76 frames) | 23.8 / 33.2 ms | 3.9% | 41.9 / 55.1 ms | **100%** |
| At boundaries (35 frames) | 21.5 / 33.2 ms | 2.9% | 36.6 / 53.3 ms | 57.1% |

- **Worst frame:** 37.4 ms at 960×540 and 90.0 ms at 1280×720.
- **Peak memory:** at 960×540, 309 MB for the process and 189 MB of GPU textures (three engines, the mix and the strip); at 1280×720, 302 MB and 283 MB.
- **Key press to updated picture:**
  - 960×540: an assign takes 37 ms and a split 35 ms;
  - 1280×720: an assign takes 47 ms and a split 29 ms.
- **Choosing a tier:** at the settings' live tier, a mix zone (two looks at once) cannot hold 30 fps. One setting, `[live] editor_height`, chooses the trade-off. I did not lower anything else.

**Screenshots** (`out/editor/`, 1920×1260, made by `--screenshot`):
1. `1_opening_5s.png`: the opening, V4, paused and refined to final density.
2. `2_mix_zone_V2_to_V3_167.3s.png`: inside the V2 → V3 mix zone.
3. `3_after_split_and_assign_V3_at_60s.png`: after a scripted split at 60 s and an assign to V3. The strip shows the new boundary with its mix band and the V3 block.

**Proofs**, with the step 11 code, all frame-identical in both orientations:
- V1: switch on = C and off = A on 300/300 frames (`out/phase2/v4/checks/v1_reproof_step11.txt`).
- V2: `v2_proof.sh`, 1200/1200 frames (`out/phase2/v2/step11_proof.txt`).
- V3: `v3_proof.sh`, 600/600 frames (`out/phase2/v3/step11_proof.txt`).
- V4: bass off = r04 on 600/600 frames (`out/phase2/v4/checks/r04_proof_step11.txt`).

## Notes

- **Snapping to hits:** the onset hits are about 4 per second, so a split moves at most about 0.15 s from the playhead. Holding Option splits exactly at the playhead.
- **Split at the playhead:** when a split snaps to a hit just before the playhead, the playhead ends up in the new second half. Keys after the split then act on that half; the title bar names the stretch they act on.
- **Not tested by hand:** I could not listen through the editor or use it with a real mouse. Keys and drags were driven through their handlers in a real window, and audio was only opened, paused and silent. The first real session should confirm sound sync and the feel of dragging.
- **New files:**
  - `viz/song.toml`, `viz/arrangement.py`, `viz/editor.py` and `viz/shaders/mix.frag`;
  - `viz/dev/test_arrangement.py`, `viz/dev/editor_vs_render.py` and `viz/dev/cuts_side_by_side.py` (from step 8).
- **New dependencies:** none.
- **Snapshot:** `snapshots/20261204_1630_step11_section_editor`.

## Update 2026-12-04 16:50 IST: step 11b, four fixes from review, and the audio clock

The reviewer's four fixes are done, and one more problem found while checking fix 3 is fixed at its root (item 5). No look code changed.

1. **Split, then a number, now acts on the part from the split onward.** While paused, a successful split puts the playhead on the new boundary, so the next 1–4, X or Backspace acts on the new right-hand stretch. While playing, the playhead is left alone.
2. **Notes stay true.**
   - Changing a stretch's look drops its note along with its `set`. The title bar and terminal say what was dropped, and undo restores both.
   - A split leaves the note on the left half only.
3. **No idle redraw.** The loop presents only when something changed: a new video frame, more refinement, an edit, a key, a click or drag, or a resize. Otherwise it sleeps in `wait_events` until the next thing is due: the next video frame while playing, or the title's refresh twice a second while paused.

   Measured in a real window (`out/editor/idle_check.txt`):

   | | Presents per second | Loop wake-ups per second |
   |---|---|---|
   | Old loop, paused and refined, `swap_interval(1)` | 97 | |
   | New loop, same state | 0 | 2 (the title) |
   | New loop, playing | 30.8 (143 distinct frames of 145 due) | |

   **Why `swap_interval(1)` did not hold the loop to the display rate:** GLFW reports a 60 Hz display, yet the old loop presented 97 times a second. So the buffer swap here returns without waiting for the display refresh.
   - I can't see the cause from inside the session (not verified).
   - On macOS, GLFW passes the swap interval to Apple's OpenGL, which now runs on Metal. That stack is known not to block swaps in some cases, for example when the window is covered or not frontmost; that is extrapolated, not measured.
   - Either way the swap interval is only a hint here, so pacing is now done explicitly.
4. **A drag ends where the button came up.** On release, the boundary is moved to the release position (snapped, or free with Option) and then committed. The last move event no longer decides it.
5. **New finding, fixed: the sound and the clock ran slow while the picture rendered.** This also affected the single-look live window.
   - **Symptom:** in a real editor window, playing at 100 s with a silent copy of the song, the song clock advanced 2.36 s in 3.97 s of wall time (0.59×). The old loop gave the same 0.59×, so this predates step 11b.
   - **Cause:** sounddevice calls a Python callback for every audio buffer. That callback needs the interpreter lock, which the picture's thread holds while frames render. A bare audio stream ran at 1.000× real time. The same stream beside back-to-back rendering, with no window at all, ran at 0.189×.
   - **What the user would have heard:** dropouts, and a picture moving at about 0.6× speed.
   - **Fix:** the new `viz/audio.py` plays the song in its own process (multiprocessing, spawn). For each buffer it writes which song time is heard at which moment, on the system's monotonic clock, into shared memory, and the picture reads its clock from there. It replaces the `Audio` class in `live.py`; the editor and the live window now share it.
   - **After the fix:** the same load ran at 1.000× real time with no window. In the editor, playing silently, the song clock advanced 4.78 s in 4.78 s (1.000×).
   - **Cost:** the audio process is 126 MB resident, 83 MB of it the song as float32. The song no longer sits in the picture's process, so the net cost is about 43 MB.
   - **Not verified:** by ear. The first real session should confirm the sound is clean and in sync.

### Checks

- **`viz/dev/test_arrangement.py`:** 24/24 checks (`out/editor/test_arrangement.txt`). It was 19; the new ones are:
  - notes dropped on a look change and restored by undo;
  - a split's note kept on the left half only;
  - through the editor's own handlers (hidden window, saving to a second temporary copy):
    - S while paused at 54.000 s splits at the hit at 54.023 s and puts the playhead on it, then 3 changes the right half and leaves the left untouched;
    - a drag ends at the release position (snapped), not at the last move;
    - an Option drag ends exactly at the release position.
- **`viz/dev/editor_vs_render.py`:** the editor's picture still equals render.py's inside a stretch, a mix zone and the fade (`out/editor/editor_vs_render.txt`).
- **Real arrangement file:** the editor was never opened on `viz/song.toml` with saving on. Its checksum was the same before and after every run (`8c4a536d…`).
- **live.py:** `live.py --benchmark` still runs.
- **Screenshot 3** (`out/editor/3_after_split_and_assign_V3_at_60s.png`) was re-made with the fixed split: the playhead sits on the new boundary (60.05 s) and the right half is V3.
- **Snapshot:** `snapshots/20261204_1648_step11b_editor_fixes`.

## Update 2026-12-04 17:12 IST: step 11c, a click on a boundary no longer moves it

**The problem.** The user's first session changed one thing they did not ask for: the V2 → V3 boundary moved from 167.5 to 167.42666666666668 s. Since 11b, a release always committed the snapped release position. Pressing near a boundary that is not itself on a snap point, and releasing in place, therefore jumped it to the nearest hit.

**The fix** (`viz/editor.py`):
- A press on a boundary becomes a drag only once the cursor has travelled 3 points (`DRAG`) from where it was pressed.
- Until then, move events show nothing. A release changes nothing: no edit, no undo entry, and the file is not written.
- A real drag works as before and ends where the button comes up.

**Check** (`viz/dev/test_arrangement.py`, through the handlers, on a temporary copy), now 25/25:
- Pressing 2 points off the boundary at 44.000 s (where snapping would give 44.470 s), jittering 1.5 points and releasing leaves the boundary at 44.000 s, with no undo entry and the file byte-identical.
- The two real-drag checks still pass.

**The user's file:** I neither opened nor wrote `viz/song.toml`; the test only reads it to make its copy. The user's boundary at 167.4267 s is left as it is, and the snapshot leaves `song.toml` out.

**Snapshot:** `snapshots/20261204_1703_step11c_click_no_move`.

## Update 2026-12-04 17:41 IST: step 11d, the editor previews at the final tier's density

**Why.** The user saw V3 in the editor as "scuffed ... very cluttered". At the live tier's 0.5 points per pixel, V3's fibres break into separate dashes; at the final tier's 2 points per pixel they join into sheets (the reviewer's `out/review_tests/v3_preview_2026-12-04/`). Density changes the look itself, so the editor now always draws at `[quality.final] points_per_pixel`, and picture size is what gives.

### Changes

1. **The editor draws every frame at 2.0 points per pixel.**
   - There is nothing left to refine, so pause-to-refine, the "refining" state, `--refine` and `Timeline.refine` are removed.
   - Paused, the editor presents once and then sleeps.
   - live.py, the single-look window, is unchanged.
2. **`[live] editor_height = 450`** (800×450), down from 540.
   - At 540 and final density, single-look frames took a median of 29.9 ms, with 36.8% over 33.3 ms (`out/editor/benchmark_final_540.txt`).
   - At 432 (768×432) it was 0.9% over, against 1.3% at 450 in the same session (`benchmark_final_432.txt`, the first `benchmark_final_450` run). The gain is small because a fixed share of each frame's cost does not shrink with the picture.
   - So 450 is the largest size whose single-look p95 sits at or under the budget.
3. **Found and fixed: V2's sample set was cut down at small sizes.** V2's crystal is meant to be a fixed set of samples (12000 pieces × 80), the same at every tier. But `Engine.add_points` drew only as many as the tier asked for. At 800×450 that is 720k of the 960k samples, so in-focus shards lost a quarter of their samples in the editor (and in live.py), while the 1080p render (4.1M asked) drew them all.
   - The crystal is now always drawn whole.
   - The final render is unchanged: the V2 proof is 1200/1200 in both orientations.

### Checks

**Benchmark, 800×450 at 2.0 points per pixel, whole song** (`out/editor/benchmark_final_450.txt`, the second run):
- **Overall:** median 22.3 ms, p95 33.9 ms; 5.7% of frames over 33.3 ms.
- **Single look:** median 22.2 ms, p95 33.0 ms; 4.7% over. By look:

| Look | Median | p95 | Frames over 33.3 ms |
|---|---|---|---|
| V1 | 26.4 ms | 34.5 ms | 165 of 2377 |
| V2 | 15.9 ms | 36.3 ms | 114 of 1183 |
| V3 | 21.8 ms | 26.4 ms | 7 of 1301 |
| V4 | 18.1 ms | 26.0 ms | 63 of 2503 |

- **Hand-overs:** they do not hold 30 fps. Frames over 33.3 ms in each:

| Hand-over at | Length | Frames over | Median |
|---|---|---|---|
| 44.18 s | 0.6 s | 18 of 18 | 45.9 ms |
| 87.79 s | 0.6 s | 18 of 18 | 47.9 ms |
| 124.94 s | 0.15 s | 4 of 4 | 38.1 ms |
| 167.52 s | 0.6 s | 18 of 18 | 46.2 ms |
| 211.51 s | 0.6 s | 17 of 18 | 34.8 ms |

  Each 0.6 s mix plays at roughly 21–28 fps. Holding 30 fps through a mix at this density would need a picture of about 300 lines.
- **Runs vary.** The first 450 run gave V1 36 and V4 0 frames over, with a worst frame of 69 ms; the second gave V1 165 and V4 63, with one 206 ms spike. I don't know why; nothing else of mine was running.
- **Memory:** peak RSS 289 MB, and 139 MB of GPU textures.
- **Key press to updated picture:** an assign takes 37 ms and a split 23 ms.

**Other checks:**
- **The editor's picture is render.py's,** at 800×450 and the final tier, inside a stretch, a mix zone and the fade: identical (`out/editor/editor_vs_render.txt`).
- **`test_arrangement.py`:** 25/25.
- **Screenshots:** the three in `out/editor/` were re-made at 800×450, final density.
- **Proofs, frame-identical in both orientations:** V1 300/300, V2 1200/1200, V3 600/600, V4 600/600.
- **`viz/song.toml`:** neither opened nor written; the snapshot leaves it out.
- **Snapshot:** `snapshots/20261204_1741_step11d_editor_final_density`.

## Update 2026-12-04 19:04 IST: step 12, layered looks in a stretch, drawn as one picture

Brief: `briefs/step12_layered_looks.md`. **Built as briefed.**
- A stretch keeps its look as the base and can carry up to two layers. Each look's light is resolved on its own; the layers' light is added to the base's at their strengths; then the base look's lens runs once on the sum.
- The base's pulse flash brightens the whole sum.
- Plain stretches give exactly today's frames.
- The editor's picture equals render.py's for layered stretches too.
- **One open point:** a layered stretch does not hold 30 fps in the editor (numbers below). The final render is not affected.

### How it works

**Arrangement** (`viz/arrangement.py`):
- A stretch may have `layers = { "v1" = 0.35 }`. Validation:
  - at most two layers;
  - each must be another look;
  - strength above 0 and at most 1.
- A layer uses its look's settings from `timeline.toml`; the stretch's `set` belongs to the base only. The file writes and reads back identically.
- New operations:
  - `toggle_layer` adds at 35% or removes, and refuses a third layer;
  - `layer_strength` steps by 5% within 5%–100%;
  - `label`, for "V1 + V3 35%".
- `assign` keeps layers, but removes one that equals the new base; undo restores it. `split` copies layers to both halves.

**Engine** (`viz/engine.py`):
- `finish()` is now `resolve()` (points to light, with the look's own exposure, density curve and palette) followed by `lens()` (bloom, streaks, hatch, composite, soften, grade, film). A plain look runs the same passes in the same order.
- New `add_light(layer, strength)`, a one-pass additive blend (`shaders/add.frag`), adds a layer's resolved light into the base's before its lens.
- Layer engines run only points and `resolve`; their lens textures are never used. The pool's engines are interchangeable, so they still allocate them.

**Flash** (`viz/params.py`):
- The exposure is kept as its parts: steady × flash × bass, multiplied in the same order as before, so plain frames are bit-identical.
- A layer's exposure is its own steady × the base's flash × its own bass.
- Everything else a layer does on its pulses (re-forming, kicks, drift, V2's glare, V1's centre flare) stays.

**Timeline** (`viz/timeline.py`):
- For a layered stretch: the base draws and resolves, each layer draws and resolves, each is added at its strength, and the base's lens runs once.
- Hand-overs still mix the two stretches' finished pictures.
- The engine pool grows past its size only while every engine is busy (a hand-over between layered stretches needs up to five), and shrinks back afterwards.

**Editor** (`viz/editor.py`):
- Shift+1…4 adds a layer at 35% or removes it. It does nothing for the stretch's own look, and says so when a third layer is refused.
- `[` and `]` change the strength of the layer touched last on this stretch by 5%.
- 1…4 keeps layers, except one equal to the new base.
- **Strip:** under the base colour, a band per layer in its look's colour, as tall as its strength, with the label "V1 + V3 35% + V4 40%".
- **Title bar:** the same label.
- **Help:** the help line and the docstring have the new keys.
- **Screenshots:** the script language gains `layer N`, `stronger` and `weaker`, and screenshots now draw the title line above the picture.

### Checks

**Plain stretches unchanged** (`out/review_tests/layering_engine_2026-12-04/proof_plain/proof.txt`):
- The step 11d code against the step 12 code, at 960×540. Both read the same frozen copy of the user's current `song.toml`.
- New = old on 150/150 frames (123.5–128.5 s), 45/45 (167.0–168.5 s), 45/45 (211.0–212.5 s) and 660/660 (224–246 s).
- Proofs, in both orientations: V1 300/300, V2 1200/1200, V3 600/600, V4 600/600.

**Layered: the editor equals render.py** (`viz/dev/editor_vs_render_layers.py`, `editor_vs_render_layers.txt`), at 800×450 and final density:
- inside V1 + V3 35% (frame 3000): identical;
- inside the hand-over from that stretch into the plain V4 stretch at 124 s (frame 3746, both showing): identical.

**A vanishing layer** (frame 3000, V1 with V3 against V1 alone):

| V3 strength | Max difference | Mean difference |
|---|---|---|
| 0.0001 | 0.0025 (under one 8-bit step, 0.0039) | 0.00005 |
| 0.05 | 0.31 | 0.028 |
| 0.35 | 0.72 | 0.12 |

Even 5% is clearly visible, because each look's light is resolved at its own full exposure.

**`test_arrangement.py`:** 40/40 on temporary copies (`out/editor/test_arrangement.txt`).
- The 15 new checks cover:
  - add a layer;
  - its own look does nothing;
  - strength up stops at 100% and down stops at 5%;
  - a second layer;
  - a third is refused;
  - changing the base to a layer's look removes that layer;
  - undo brings it all back;
  - split copies layers;
  - remove, and remove the last;
  - undo and redo, and undo all back to the original bytes;
  - through the handlers: Shift+3 then `]` gives "V1 + V3 40%" in the title, and Shift+1 on a V1 stretch does nothing.
- The file on disk is compared after each step.

**Screenshots** (`out/editor/`), made from the real file with saving off; the layers exist only in memory:
- `4_layered_stretch_V1_plus_V3_and_V4_at_100s.png`
- `5_title_while_strength_changes_V4_plus_V1_at_220s.png`

### Speed and memory (`layer_bench.txt`; editor 800×450, final density, draw + present)

| | Median | p95 | Frames over 33.3 ms | Engines | GPU textures |
|---|---|---|---|---|---|
| One look, V1 (60–70 s) | 22.2 ms | 26.6 ms | 0% | 3 | 139 MB |
| Base + one layer: V1 + V3 35% | 38.3 ms | 42.9 ms | 97.6% | 3 | 139 MB |
| Base + two layers: V1 + V3 + V4 | 48.7 ms | 52.9 ms | 100% | 3 | 139 MB |
| Hand-over between two layered stretches (V1+V3+V4 → V1(lift)+V2+V3) | 82.1 ms | 91.0 ms | 100% | 5 | 230 MB |

- Peak RSS: 307 MB.
- **A layered stretch plays at about 26 fps with one layer and 20 fps with two in the editor;** a hand-over between two layered stretches drops to about 12 fps for its 0.6 s. Each look draws its full point count at final density, so the cost adds up.
- **Options (the choice is yours; nothing was lowered):**
  1. Accept it. The editor is a preview, and the final render is unaffected.
  2. A smaller editor picture. Cost scales with picture area, so 640×360 would put base + one layer near 25 ms and base + two near 31 ms, at the cost of a smaller preview for every stretch. This is an estimate, not measured.
  3. Draw layers at fewer points in the editor only. This would break "the editor's picture equals the render", so I don't recommend it.

### Clips for the user (`out/review_tests/layering_engine_2026-12-04/`)

1080p final, both orientations, from temporary arrangements made from a frozen copy of the user's `viz/song.toml`. Their arrangement files are in `arrangements/`.

| Clip | Stretch and layers | Render time (one at a time) |
|---|---|---|
| `1_outro_3m31-4m08_V4_plus_V1_at_full_strength_{16x9,9x16}.mp4` (211.06–248 s) | the user's outro stretch (V4 with its own `pulse.min_gap` 0.3) + V1 at 100%; the first 0.44 s is the end of the V3 stretch and the hand-over at 211.5 s | 252 s (227 ms per frame) |
| `2_outro_3m31-4m08_V4_plus_V1_at_half_strength_{16x9,9x16}.mp4` | the same, with V1 at 50% | 244 s |
| `3_chorus_1m27-1m57_V1_plus_V3_at_35_percent_{16x9,9x16}.mp4` (87.42–116.52 s) | the user's lift stretch (V1 with its own settings) + V3 at 35%; it starts in the hand-over from the stretch before | 197 s |
| `4_slow_build_2m47-3m31_V2_plus_V3_35_then_plus_V1_25_{16x9,9x16}.mp4` (167.42–211.06 s) | see the note below | 359 s (274 ms per frame) |

- **Clip 4 is more than layers added.** The user's file has V3 as the base from 167.43 s. To give the brief's "V2 + V3 0.35, then also V1 0.25", that copy has V2 as the base there with V3 at 35%, and is split at 181.97 s (the split's usual 0.6 s mix) with V3 35% + V1 25% from there. V2 stays the main picture.
- **Peak memory while rendering at 1080p:** 431 MB for the process and up to 774 MB of GPU textures (clip 4's hand-overs). ffmpeg peaked at 107 MB.
- **Contact sheet:** `contact_sheet_every_6s_16x9.jpg`.


### Files

- **New:** `viz/shaders/add.frag`, `viz/dev/editor_vs_render_layers.py`, `viz/dev/layer_bench.py`.
- **Changed:** `engine.py`, `params.py`, `timeline.py`, `arrangement.py`, `editor.py`, `dev/test_arrangement.py`.
- No look and no look setting changed. The real `viz/song.toml` was only read, and its checksum was the same before and after the runs that read it.
- No full-song render. No new dependency.
- **Snapshot:** `snapshots/20261204_1904_step12_layered_looks`, without `song.toml`.
