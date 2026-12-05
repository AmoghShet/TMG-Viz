# Step 11: a section editor on the live window

Written 2026-12-04 16:05 IST by the reviewer. For the builder. Time box: about 90 minutes. Starts after step 10 passes its proof. Do not change any look.

## What the user said

> "Now we have our four essentially, but our four different styles of videos don't match up with the sections of the song in terms of style. So our next batch of work is basically going to be just, hey, this section to this section, probably use this. This section to this section, probably use this. Would there be any way where I could like actually do it via a GUI and maybe also see like a very low resolution preview, sort of like an editor?"

I proposed turning the live window into that editor and the user said "Yes, build it". The user is a musician, not a programmer. They will run one command and work by ear and eye.

## What it is

The live window, playing the whole-song arrangement instead of one look, with a strip under the picture where the user says which look plays where. What they arrange is what the final render uses.

Today `live.py` refuses `[look] active = "timeline"`, and `Timeline.frame` mixes pictures on the CPU. Both have to change for this.

## The arrangement file

1. **The arrangement moves out of `timeline.toml` into its own small file** that the editor rewrites whole (your choice of name, e.g. `viz/song.toml`). `timeline.toml` keeps the looks and loses its `[[timeline]]` block. One place only: a settings file that still contains `[[timeline]]` is an error.
2. It starts as exactly today's arrangement (seven stretches, their `crossover` and `set` values). The comments become a `note` field per stretch.
3. **The fade to black at the end becomes a song-level setting**, applied to whatever is showing. Today it is attached to the last stretch (`fade = [225.0, 245.0]`), so splitting that stretch would un-fade the second half.
4. `render.py` and the full-song scripts read the same file.
5. **Proof that nothing moved:** with the untouched arrangement file, timeline frames match the present code exactly, at least across 123.5–128.5 s (two hand-overs), 167.0–168.5 s (a mix), 211.0–212.5 s and 224–246 s (the fade).

## The window

Picture on top, as now (16:9, `V` flips to the 9:16 view). Under it a strip about 90 points tall showing the whole song:

- one block per stretch, coloured by look, labelled V1–V4 in readable text;
- boundaries as lines; where a hand-over mixes, the mix zone is visible;
- the song's loudness curve behind the blocks, so the user can see where the song changes;
- the song's structure marks (`[[sections]]`: intro, a, lift, breakdown, climax, outro) with their names, and a time ruler in m:ss;
- a small mark on stretches that carry their own settings (`set`);
- the playhead;
- one line of key help.

There is no text drawing in the engine. Drawing the strip with PIL into a texture whenever the arrangement changes, and the playhead separately, is probably the cheapest way; your call. The title bar shows the time, the look under the playhead, play state and frame rate.

## Editing

There is no separate selection. Every action applies to the stretch under the playhead.

| Input | Does |
|---|---|
| Space | play / pause (pause still refines to final density) |
| ← / → | back / forward 5 s |
| ↑ / ↓ | jump to the previous / next boundary |
| Click on the strip | move the playhead there |
| 1 2 3 4 | the stretch under the playhead becomes V1 / V2 / V3 / V4 |
| S | split at the playhead; both halves keep the look and settings |
| Backspace | remove the boundary at the start of this stretch (it joins the one before) |
| Drag a boundary | move it; it cannot pass its neighbours |
| X | hand-over into this stretch: hard cut ↔ 0.6 s mix |
| Cmd+Z / Shift+Cmd+Z | undo / redo |
| V | 16:9 ↔ 9:16 view |
| Esc | quit |

Rules:
- Splits and dragged boundaries snap to the song's hits (the densest pulse list you have) and to the structure marks. Holding Option places freely.
- A new boundary from a split is a 0.6 s mix (the value most existing ones have).
- `set` values belong to a look. When a stretch changes look, its `set` is dropped and the window says so (title bar or terminal); undo brings it back. Assigning the look a stretch already has does nothing.
- Every edit is written to the arrangement file at once, so the file always equals what is on screen. At launch, copy the file to `out/arrangements/` with a timestamp, so any session can be rolled back.
- Edits work while playing. The picture and the strip update at once.
- The `C` and `B` toggles and the 1–9 section jumps do not exist in this mode. Whether the single-look live window stays as your own tool is your call; if it stays it is unchanged.

## The preview must be the real thing

- At the same size and point count, the editor's picture at time t equals `render.py`'s for the same arrangement: inside a stretch, inside a mix zone and inside the fade.
- Live tier as now (960×540, 0.5 points per pixel).
- No hitch when playback crosses a boundary: have what the next stretch needs ready before it is needed.
- If a mix zone (two looks at once) cannot hold 30 fps at the live tier, say so with the numbers. Do not lower its quality quietly.

## Checks before reporting

- Play-through of the whole song at the live tier, measured: share of frames over 33.3 ms overall, at boundaries and inside mix zones; peak memory (process and GPU). This is an 8 GB machine.
- Time from a key press to the updated picture, for an assign and for a split.
- An automated test of the edit operations, run on a temporary copy of the arrangement file, never the real one: assign, split, merge, drag (snapped and free), hand-over toggle, undo and redo, `set` dropped on a look change and restored by undo, and the file on disk after each.
- A way to save the window's picture without a person: e.g. `--screenshot PATH --start T`. Give me three: the opening, a mix zone, and after a scripted split + assign.
- V1, V2 (step 10), V3 and V4 proofs.

## Do not

- Change any look, or any look's settings.
- Re-arrange the song yourself. The file starts as today's arrangement; the choices are the user's.
- Re-render or re-join the full song.
- Add a dependency without saying what it costs in memory and disk.

## Deliver

- The one command that opens the editor, with no arguments, and the key list in the module's docstring.
- The screenshots in `out/editor/`.
- Report (new `reports/phase_7.md` or your naming), timestamped NOTES.md entry (append only), snapshot. End your turn.
