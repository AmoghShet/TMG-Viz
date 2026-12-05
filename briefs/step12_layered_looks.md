# Step 12: more than one look in a stretch, drawn as one picture

Written 2026-12-04 18:35 IST by the reviewer. For the builder. Time box: about 2 hours; if the engine part alone is taking that long, stop and report where it stands. Do not change any look's settings.

## Why

The user's whiteboard plan has rows that combine looks ("A mix of V1 & V3", "V2 + V3 + a lil V1 or V4", "V4 or V4 + V1"). They said "need to experiment to see". I made quick composites by stacking finished renders with ffmpeg (`out/review_tests/layer_tests_2026-12-04/`). Their verdict, in their words:

> "Man, these layerings kind of suck. Only the outro kind of looks good. The chorus, a mix of V1 and V3, might look good in motion with the rest of everything. But then the problem right now is that they just look like two images that are layered on top of each other with not a lot of interaction between them, you know? And I think like the V3 is overpowering in this case."
>
> "i want v2 to be more prominent here its being overpowerd"
>
> "I said built up for a reason, not replaced or overpowered"

I told them what a real version would be, and they said "Yes, build it":

> "the engine would have to draw both looks into the same light before the glow, flashes, streaks and grain are applied, so a flash hits both and one look's bright parts glow over the other."

Build exactly that. Nothing more inventive: no new motion, no look reacting to another look's shapes.

## What it is

A stretch has its look as now (the **base**, always at full strength) and may carry **layers**: other looks added on top, each with a strength.

1. **Arrangement file.** A stretch may have `layers`, look name to strength, e.g. `layers = { v1 = 0.35 }`. Strength is above 0 and at most 1. At most two layers. A layer cannot be the stretch's own look. A layer uses its look's settings as they are in `timeline.toml` (no per-layer `set`; the stretch's `set` still belongs to the base look only). `arrangement.py` validates and writes it; the file must still survive write and re-read.
2. **One picture.** Today each look runs its whole chain on its own (points, `resolve`, bloom, streaks, hatch, composite, soften, `final`). In a layered stretch: each look's light is resolved on its own, with its own exposure, density curve and palette, so each still looks like itself. The layers' light is added to the base's, each times its strength. Then the lens runs **once** on the sum, with the **base** look's lens settings: bloom, streaks, hatch, soften, fringe, vignette, roll-off, grain, dust, hairlines. So a bright part of a layer throws the base's glow and streaks, and the highlights roll off once (the composites washed out to grey because two finished pictures were stacked).
3. **One flash.** The base look's pulse flash brightens the whole summed light. A layer's own flash is not applied on top of it. Everything else a layer does on its own pulses (re-forming, kicks, drift) stays as it is.
4. **Hand-overs** between stretches stay as they are: the two stretches' finished pictures mix over `crossover` seconds. Either side may be a layered stretch.
5. A stretch with no layers must give exactly the frames it gives today.

How you do it inside `engine.py` and `timeline.py` is yours. If a layer engine does not need its own lens textures, don't allocate them.

## The editor

Edits apply to the stretch under the playhead, as now.

| Input | Does |
|---|---|
| Shift+1 … Shift+4 | add that look as a layer at strength 0.35, or remove it if it is already a layer. Does nothing for the stretch's own look. Says so in the title bar when a third layer is refused. |
| [ and ] | strength of the layer touched last on this stretch, down / up by 0.05, kept within 0.05 … 1.0 |
| 1 … 4 | change the base look as now; layers stay, except a layer that equals the new base, which is removed |

- Split copies the layers to both halves. Undo and redo cover all of it. Every edit is saved at once, as now.
- The strip shows a layered stretch at a glance: under the base colour, a band per layer in that look's colour, its height following the strength, and the label reads like `V4 + V1 35%`. The title bar shows the same for the stretch under the playhead. Add the keys to the help line and the module docstring.

## Speed and memory

Two or three looks per frame cost two or three times the points. Measure at the editor's size (800×450, final density): frame time for one look, base + one layer, base + two layers; peak memory (process and GPU) for the worst case you can reach (a hand-over between two layered stretches). 8 GB machine. If a layered stretch cannot hold 30 fps in the editor, report the numbers and what the options are. Do not lower its quality quietly.

## Checks before reporting

- Stretches without layers: timeline frames identical to the present code across 123.5–128.5 s, 167.0–168.5 s, 211.0–212.5 s and 224–246 s, plus the V1, V2, V3 and V4 proofs.
- A layered stretch: `editor_vs_render` identical inside the stretch and inside a hand-over into a plain stretch.
- A layer at a vanishing strength gives the base picture (within rounding); say what you measured.
- `test_arrangement.py` gains: add and remove a layer, strength up and down with its limits, third layer refused, base changed to a layer's look, split, undo and redo, and the file on disk after each. On a temporary copy, never the real file.
- Two editor screenshots: a layered stretch on the strip, and the title bar while a strength is changed.

## Clips for the user to judge

From a temporary arrangement (a copy of `viz/song.toml` with only the layers added), 1080p final, both orientations, into `out/review_tests/layering_engine_2026-12-04/`, named in plain words:

1. Outro, 211.06–248 s: V4 (with the `set` the user's file gives that stretch) + V1 at strength 1.0. The composite of this pair is the one they said "kind of looks good" (`4_outro_3m31-4m08_V4_and_V1.mp4`).
2. The same with V1 at 0.5.
3. Chorus, 87.42–116.52 s: V1 (with the `set` the user's file gives it there) + V3 at 0.35. V3 overpowered V1 at equal strength, so V3 stays the fainter one.
4. If time remains: slow build, 167.42–211.06 s: V2 + V3 at 0.35, and from 181.97 s also V1 at 0.25 (two stretches). V2 must stay the main picture.

The times are bar lines (132 BPM, bar 1 at 0.152 s; see `TMG_stems_analysis.md`).

## Do not

- Open the editor on `viz/song.toml` with saving on, or write that file. It is the user's.
- Change any look or its settings, or add layers to the real arrangement.
- Re-render or re-join the full song.
- Add a dependency without saying what it costs in memory and disk.

## Deliver

Report (append to `reports/phase_7.md` or a new file), timestamped NOTES.md entry (append only), snapshot. End your turn.
