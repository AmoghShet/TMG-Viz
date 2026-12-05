# Plan: audio visualiser for "Today's Modern Graves"

**Written:** 2026-12-03 23:55 IST · **Revised:** 2026-12-03 23:55 IST (live preview added, 60 fps, 4K vs 1080p options) · **Timings corrected from phase 0 measurements:** 2026-12-04 00:25 IST · **Every-frame study of all four references folded in:** 2026-12-04 01:52 IST (§3, §6.8, §7, §8, §10, §13) · **Frame rate set to 30 fps (your decision):** 2026-12-04 01:57 IST · **Status:** phases 0 and 1 done and reviewed (2026-12-04 00:59 IST); phase 2 (look matching) in progress: **V1 approved by you 2026-12-04 03:55 IST** (the haze version "A" plus the centre flare "C", with an on/off switch that turns the flare off and gives A); V4 next · **V4 2026-12-04 04:55 IST:** builder made rounds r01–r10; you prefer **r04** (cross less obvious) and rejected r10; builder stopped by you; direction for V4 is open · **Overnight 2026-12-04 (finished 07:40 IST):** all four looks built, the whole song on one timeline, full 1080p30 renders in `out/full/` (`TMG_full_1080p30_*_v2.mp4` is the newer one, with improved V2 and V3), patches for every look in `out/patches/`. V2 and V3 are first passes and not approved by you. Assumptions made for you are in §13
**Related files:** `TMG_analysis.md` (the song), `VISUALISER_refs_analysis.md` (the four reference clips, called V1–V4 here), `refs/` (reference frames), `refs/motion_study/FINDINGS.md` (how each reference moves, measured on every frame), `NOTES.md` (running log).

---

## 1. Summary

- **What we build:** one rendering engine with two outputs. A **live window** plays the song with the visuals in real time, so you can judge and adjust before any long render. An **export** command renders the same thing at full quality into a video file. Both use the same shaders, the same settings file and the same audio data, measured in advance.
- **No blind renders:** the long final render starts only after you've approved every section live and on short test exports (§5.1).
- **How the picture is made:** the way the references appear to be made.
  - Millions of tiny additive light points, shaped into strings, sheets and clouds by a flow field.
  - A glitter and bokeh particle field.
  - A lens-and-film stage (bloom, light streaks, colour fringing, grain, dust) that supplies the cross flares and the grunge.
- **Four looks, one engine:** each reference is a preset of the same engine, so the video can morph between looks instead of cutting.
- **Movement is pulsed, not drifting:** every reference changes hard about five times a second and is calm in between (§3). The song pulses at the same rate, so its own pulse drives this (§6.8).
- **Art decisions live in one data file** (`timeline.toml`): which look plays where, how strongly each sound drives each visual, colours, symmetry. Defaults are taken from the references. You change the file, or tell me to. The code doesn't hold opinions.
- **One video, two orientations:** a 16:9 master built so it also works turned 90° as 9:16.
- **Order of work:** match each look as a still, then motion, then audio, then the whole song. You approve at each gate.
- **Feasibility is tested:** this Mac's GPU drew 4 million flowing points into a 4K frame in 63 ms (§9).

---

## 2. The brief, as I understand it

1. A visualiser for "Today's Modern Graves" (4:08) that looks very close to the four references. Not a one-to-one copy, but the same style: grungy texture, cold, electronic.
2. Different reference looks can be used for different parts of the song, where they suit.
3. One video that works as 16:9 and as 9:16. I read "flip" as rotating the same video 90°. If you meant something else, see §13.
4. Symmetry is a seasoning, not the dish. The target is a mix of **hypersymmetry** (the cross, the sparkles) and **organic, asymmetric flow** (the nebula).
5. Colour, motif and mood come from the references and from you. I don't add my own.
6. You want to watch it run live before committing to an export that takes hours.
7. The final is 30 fps, the references' own frame rate (your decision, 2026-12-04; first planned as 60). 4K or 1080p is open (§9).
8. Added 2026-12-04, after you saw the plain phase 1 test pattern: the result must not look clean, regular or computer-generated. It needs the references' grit, unpredictability and organic liveliness. The blocky, cross-hatched glow with grain that showed on flash frames is wanted as a sustained texture that is clearly visible in motion (your example images are in `refs/user_feedback_2026-12-04/`).

---

## 3. What the references are made of

I looked at full-resolution frames, 2× crops (`refs/texture_crops_2x.jpg`) and frame sequences (`refs/v1_seq.jpg`, `refs/v4_burst_seq.jpg`). This is my reading of the ingredients. Confidence is medium unless stated.

| Look | Ingredients seen in the frames |
|---|---|
| **V1 Nebula cross** | Wispy volumes with sharp filament edges. That is what folded sheets of points look like: bright lines where a sheet folds over itself. The cross is thin and often incomplete (one arm, or an L shape). Part of it is a **seam**: the cloud has different brightness on each side of the horizontal and vertical axes. Blue and lavender with small amber patches. Heavy dark edges. |
| **V2 Bokeh rain** | Glitter at many depths. Out-of-focus pieces become soft discs. In-focus pieces are small irregular squiggles, not round dots. Soft dark vertical bars (out-of-focus foreground objects) plus one horizontal band. Thin hairline streaks. It may be real macro footage; I can't tell. |
| **V3 Silk ribbons** | Translucent sheets with a fibre grain that runs along the flow. White blow-out where sheets cross. An azure and pink split. A few faint horizontal streaks. |
| **V4 Prism cross** | Curtains of thin parallel strings. A dotted "horizon" line. A hot core with long, thin streak arms. Bursts of straight rays at random angles mixed with curly fibres. In dim areas you can see individual dots (stipple). |

**Where the grunge comes from** (all four): stipple from individual light points, film-like grain, dust specks, hairline scratches, overall softness, and video compression from the platform they were downloaded from.

### How they move (measured on every frame, 2026-12-04)

My first pass sampled about one frame per second and described all four as slow, drifting pictures. That was wrong. Full numbers and the frame sheets are in `refs/motion_study/FINDINGS.md`.

**Shared by all four: a hard change about five times a second, calm in between.** None drifts steadily.

| Look | What it actually does |
|---|---|
| **V1** | **Kicks and settles** every 0.2 s: the smoke re-forms for 2–3 frames and brightness flares, then about 4 calm frames. After half a second a quarter of the fine structure is left, and it stays there: that quarter is the fixed core and cross. Each cross half-arm flares and dies on its own and is absent 20–34% of frames. The core never goes out. |
| **V2** | **About 20 separate scenes cut together**, one roughly every 2 s (a bar of its music), each with its own colour and layout: fixed dark bars, an open bokeh field, or a frame mirrored top to bottom. After every cut the picture **churns and settles** over about 1.2 s. Nothing travels across the frame; there is no "rain". The whole frame's exposure flutters every 5–9 frames, deeply. It is sharpest when dark and quiet, and soft and bloomed when loud. |
| **V3** | **A held shape that flashes.** The ribbons barely move (98% the same from frame to frame, 41% of fine structure still there after 1 s, none of the change is sliding). A flash every 5–6 frames without a miss: up in 1–2 frames, down in 2–3, blowing the ribbon crossing out to white. Flashes grow through the clip. |
| **V4** | Dark and sparse, but **restless**. The fibre shapes re-form five times a second at irregular gaps of 3–10 frames: curtains, fans above or below the horizon line, a tilted streak, a bare cross. Only the cross and the horizon line persist. Each half-arm flares about twice a second and is absent 30–41% of frames; the vertical pair and the horizontal pair pulse independently. One big burst: a single white frame of rays, then three frames of coloured afterglow. |

**How they react to sound** (V1 and V2 only; V3 and V4 are silent):

- The slow rise and fall of brightness follows loudness. In V1 it trails by 300–400 ms.
- V2's fast exposure flutter follows its music's fast loudness swings with **no delay** for the first 18 s. The 200 ms delay I reported earlier for V2 was a misreading: its pulse repeats every 0.2 s, so "200 ms late" was simply the next pulse.
- V1's kicks come at its music's pulse rate, but I could not tie them frame by frame to loudness. What triggers each one is unknown.
- Rare big events carry the drama.

---

## 4. Approach and why

**One engine, two outputs.** The live window and the export run the same code. The only differences are how many light points are drawn per frame and where the frame goes (screen or video file). So what you approve live is what gets exported, at higher density. The export is not real-time: each frame takes as long as it needs, and the result is identical every time.

**Stateless frames.** Each frame is computed from its time position alone, with no memory of earlier frames. That gives four things:
- the live window can jump to any point in the song instantly;
- any still or any 10-second section can be rendered on its own, exactly as it will appear in the final;
- a crashed or interrupted final render resumes where it stopped;
- there is no slow drift or accumulated error.

The cost is that true fluid simulation (which needs history) is out. Flow is done with a moving noise field instead, traced a few steps per point. In the spike this already bends strings into fibre-like curves.

**Stack:** Python 3.13, OpenGL 4.1 via `moderngl`, GLSL shaders, numpy and librosa for audio analysis, `glfw` for the live window, `sounddevice` for live audio playback, ffmpeg with Apple's hardware encoder for export.

**Alternatives considered and rejected:**

| Option | Why not |
|---|---|
| After Effects with particle and flare plugins (probably how the references were made; low confidence) | Paid, manual, and I can't operate it for you. Not reproducible from a script. |
| TouchDesigner | Free licence is capped at 1280 px. GUI-driven. |
| A web page (WebGL) for both live view and export | The live view would be easy, but exporting 4K video through a browser is fragile on 8 GB of memory. Using the browser for live and something else for export would mean two engines to keep identical. |
| Blender | Heavy on this machine, slow to iterate, hard to match a 2D additive look. |
| True fluid simulation | Needs frame history, which breaks stateless frames. |

---

## 5. How the system fits together

```
song.wav ──► analyze.py ──► features.npz   (loudness, bands, hits, width, silences… per frame)
                                 │
timeline.toml ───────────────────┤          (sections, look weights, sound→visual amounts, colours)
                                 ▼
                           params per frame
                                 │
                                 ▼
engine:     fibre points ─┐                                               ┌─► live.py:   window + audio (real time)
            glitter/bokeh ├─► HDR frame ─► lens & film stage ─► 16:9 frame┤
            core + bars  ─┘                                               └─► render.py: ffmpeg ─► video file
```

"HDR frame" means brightness is stored with values above white, so hot areas can bloom and streak the way they do through a real lens.

**Proposed files**

```
TMG Viz/
  PLAN.md, NOTES.md, TMG_analysis.md, VISUALISER_refs_analysis.md, refs/
  viz/
    analyze.py        song → features.npz + a plot to check by eye
    timeline.toml     every art decision
    live.py           the live window
    render.py         export commands: still, clip, full
    engine.py         the shared drawing code used by both
    params.py         timeline + features → per-frame values
    compare.py        scorecard and side-by-side sheets against the references
    shaders/          fibres, glitter, core, bars, bloom, streak, grade
    palettes/         colour ramps sampled from the references
  out/                stills, drafts, master
```

### 5.1 Live preview

`live.py` opens a window that plays the song and draws the visuals in sync.

- **Controls:** space to play or pause, arrow keys to skip 5 seconds, click the timeline bar to jump, number keys to jump to a section, one key to switch between the 16:9 and 9:16 views.
- **Sync:** the picture's time comes from the audio device's playback position, so the two can't drift apart.
- **Live editing:** save `timeline.toml` or a shader and the window updates within a second, without restarting. Change a number, see the result.
- **Pause to refine:** while paused, the window keeps adding light points to the frozen frame until it reaches export density (a second or two). Any moment can be inspected at final quality without exporting anything.

**Quality tiers**

| Tier | When | What you see |
|---|---|---|
| Live | Playing | Same shaders and settings, including motion blur, with an eighth of the final point density. Fibres look thinner and grainier than the final. Good for judging timing, movement, reaction to the music and the arrangement. |
| Refined still | Paused | Export density for that one frame. Good for judging the look. |
| Section export | On request | 10–20 seconds at final settings, with motion blur. Takes minutes. The true check before committing. |
| Final | Once | The whole song, only after every section has passed the tiers above. |

**Speed, measured in phase 1 with the plain test pattern:** at 1280×720 the lens stage costs about 5 ms per frame and a whole frame about 9–10 ms. At 30 fps the allowance is 33 ms per frame, so the live window has room for about twice the point density it was tuned for at 60 fps; that gets re-tuned per look. The live tier draws 230,000 points (a quarter of a point per pixel) and the final tier eight times that density. Pausing reaches final density in about 0.1 s. The real looks will be heavier, so these numbers get re-measured per look.

---

## 6. The visual engine

All sizes are fractions of frame height, and point counts scale with pixel count. A low-resolution draft therefore looks like the final, only softer.

### 6.1 Fibre cloud (the main instrument)

Several million 1-pixel points, added together as light. Each point has a fixed identity, so the fibres hold together over time instead of boiling.

- **Seed shapes.** Points start on one of three skeletons, mixed by weight:
  - *strings*: parallel lines. Gives V4's curtains and dotted horizon.
  - *sheets*: 2D surfaces. Gives V3's ribbons and V1's filament edges.
  - *cloud*: a loose volume. Gives V1's haze.
- **Flow.** Each point is carried a few steps through a slowly changing 3D noise field. Low flow keeps the skeleton rigid. High flow folds it into ribbons and wisps.
- **Bursts.** A share of points can be thrown outward along straight rays at random angles, with curly fibres mixed in. This is V4's spray event.
- **Axis seams.** The flow field can be offset per quadrant, so the cloud mismatches across the horizontal and vertical axes. This draws V1's partial cross by contrast, without pasting a cross on top.
- **Depth of field.** Each point is shifted to its own random spot inside its blur circle. Out-of-focus fibres become soft, grainy glow.
- **Motion blur.** Each point is drawn at its own moment inside the shutter time. Blur therefore costs nothing extra, and the live window has it too (changed in phase 1 from summing a few sub-frames).

### 6.2 Glitter and bokeh field (V2)

Tens of thousands of larger particles at many depths.

- Out of focus, each is a soft disc whose size grows with distance from the focus plane.
- In focus, each is a small irregular flake with a star glint on both axes.
- Each flake has a facing direction and flashes when it turns toward the light. That gives natural twinkle without random flicker.
- The focus plane can move, which sweeps the whole field between soft discs and sharp sparks. In V2 the picture is sharp when dark and quiet and soft when loud.
- Flakes stay where they are within a scene. They twinkle and churn in place; they do not travel across the frame.

### 6.3 Core and cross

A small, very bright core. The cross arms are **not** drawn as a shape. They come from the streak filter in the lens stage acting on anything hot, so the core, bright folds and sparkles all get arms that belong to the same lens. The arms get broken up along their length, as in V4. The core is allowed to drift off-centre with the flow.

### 6.4 Bars

Soft dark bands that block light, like out-of-focus foreground objects (V2). They exist on both axes with separate strengths. They are fixed for the length of a scene and change only when the scene changes.

### 6.5 Lens and film stage (where the grunge lives)

Applied to the whole frame, in this order:

1. **Bloom:** soft glow around bright areas, at several sizes.
2. **Streaks:** long thin smears of bright areas along both axes, with separate lengths.
3. **Colour fringing:** slight separation of colours toward the edges and along the streaks (V1's rainbow arm).
4. **Softening:** the references are soft 720p video. A razor-sharp 4K render would not look like them, so fine detail is deliberately softened.
5. **Dark edges** (vignette).
6. **Highlight roll-off:** cores blow out to white with coloured halos, as in V3.
7. **Colour ramp** (§6.7).
8. **Grain, dust and hairlines:** grain that changes every frame and is stronger in the shadows, sparse specks, and thin scratches.

### 6.6 Symmetry and organic flow

The rule that the references suggest: **the optics are rigid, the matter is loose.**

- *Rigid:* streak arms, star glints, bars and seams are exact and axis-aligned. This is the hypersymmetry.
- *Loose:* fibres, haze and glitter follow the flow and drift off-centre. This is the organic part. They are usually not mirrored. The references do contain true mirroring in places: some V2 scenes are mirrored top to bottom (similarity 0.95), and V4's fans are roughly mirrored left to right (0.76).

Controls, per section, in `timeline.toml`:

| Control | What it does |
|---|---|
| `mirror` | Share of fibre points whose skeleton is reflected across an axis. The flow is never mirrored, so symmetry dissolves as the flow rises. |
| `seam` | Strength of the quadrant mismatch that implies the cross. |
| `streak_h`, `streak_v` | Arm lengths. Zero removes the cross entirely. |
| `core_drift` | How far the core wanders from the centre. |
| `flow` | How far points travel from their skeleton. |

Default leaning, following your note: the cross is partial and occasional, and the organic flow carries most of the frame.

**Events come from the matter, not from fixed places (added 2026-12-04 04:00 IST, from your reaction to V1's centre flare).** You liked the centre flare because it lands off-centre and is slightly unpredictable. Measured on every frame of that clip (`refs/motion_study/c_flare_study.py`; sheets in `out/review_tests/haze_2026-12-04/`):

- **Where:** it lights the thickest fold of smoke near the crossing, wherever that is. 18 of 21 flares sat off the crossing, typically 7% of the frame's width and up to 20%. A big one off-centre throws its own arms, so a second cross appears beside the fixed one.
- **How big:** set by how thick the smoke is at that instant, not by how hard the song hits (link between pulse strength and flare size: r = 0.35). Most are small glints; a few are large. The largest is 13 times the typical one.
- **Whether it shows:** 28 of 39 pulses were picked at random to fire, and 7 of those left nothing visible because no thick smoke was there.
- **When:** always on one of the song's pulses, never between them. Gaps between visible flares ran from 0.13 to 1.77 s.

For V1: the song decides **when** something may happen; the matter decides **where, how big, and whether**. Off-centre and uneven are wanted there, not defects.

**Corrected 2026-12-04 04:55 IST: this is not a rule for every look.** I first wrote it as one, and the builder applied it to V4 (round r10: random centre flares, shapes skipping pulses). You rejected r10: what worked on V1 "doesn't work over here. Here it just comes across too chaotic, too noisy." Measured reason, as far as numbers go: V1's haze changes slowly and softly, so a rare off-centre flare stands out against a calm ground. V4 already replaces nearly all of its mid-size shapes on every pulse (22% left after 0.2 s in r04), so random events on top of that add noise, not surprise. Each look gets this only if you ask for it.

### 6.7 Colour

Colours are **measured from the references, not chosen**. The light carries its colour from the moment it is drawn, so bloom, streaks and fringing act on coloured light, and hot areas roll off to white with coloured halos. A final brightness-to-colour ramp is kept as an optional grade. For each reference, `compare.py` collects its lit pixels across many frames and builds a ramp from darkest to brightest colour, plus the secondary colours that appear at the same brightness (V1's amber patches, V3's pink against azure). Each look uses its own reference's ramps.

Measured dominant hues: V1 blue and violet · V3 azure with pink · V4 violet and magenta · V2 shifts from violet through amber and olive to teal and lilac.

### 6.8 Pulses, re-forms and scenes (added 2026-12-04 from the every-frame study)

This is what makes the references feel alive, so it is part of every look, not a later polish step.

- **Pulse list.** When the settings load, the engine works out a list of pulse times and strengths for the whole song. Each look states where its pulses come from: the song's own pulse (the default), or an irregular seeded clock with gaps of 0.1–0.33 s (how silent V4 behaves). Because the list is worked out in advance, frames stay computable from their time alone.
- **Kick and settle.** At each pulse the flow jumps forward quickly for a moment and then eases, so the matter re-forms and then rests. Between pulses it only creeps. Each look sets how big the jump is and how fast it settles.
- **Flash.** At each pulse the exposure can jump and fall back within a few frames. V3 uses this on a nearly still shape. V2 uses a deeper version that can reach black between pulses.
- **Arm flares.** The four half-arms of the cross each get their own flare pattern, so an arm can be missing while the others are lit. The core stays lit and swells more slowly.
- **Re-forming shapes (V4).** At a pulse the fibre skeleton can change to another shape (curtain, fan above or below the horizon line, tilted streak, bare cross), morphing over one or two frames.
- **Scenes (V2).** A look can hold several layouts and colours and switch between them at set times, by hard cut or a 4-frame dissolve. After each switch the picture churns and settles over about 1.2 s.

How often the song itself pulses, measured from `features.npz`: its low-end pump peaks 3.5–4.3 times a second in every section except the breakdown, and an eighth note (0.227 s) shows up in the fast loudness curve throughout. That is the references' rate, so no beat grid is needed for this.

---

## 7. Sound to picture

### 7.1 What gets measured (`analyze.py`)

| Feature | Meaning |
|---|---|
| `level` | Overall loudness envelope |
| `sub`, `bass`, `mid`, `high`, `air` | Loudness in five frequency bands |
| `pump` | The fast rise and fall of the low end (the intro's gated pulse) |
| `hits` | Times and strengths of transients |
| `brightness` | Spectral centroid: where the energy sits, low or high. Tracks the breakdown's filter sweep (224 → 1300 Hz). |
| `noisiness` | Spectral flatness. Catches the noise burst at 2:04–2:08. |
| `width` | Side/mid ratio: how stereo the mix is at that moment |
| `silence` | Exact start and end of the full-band dropouts. Measured in phase 0: 0:14.1–0:14.6 and 0:28.1–0:29.1, plus short gate-like gaps (under 0.1 s) at 0:22.7, 0:24.5 and 1:59.5–2:03.3. Which gaps count as a cut to black is set by a threshold and a minimum length in `timeline.toml`. |
| `chord_change` | The chord steps in the breakdown and climax (F, E♭, D♭, B♭), 3.62 s apart, which is 8 beats at 132 BPM. Clean in the breakdown, patchier in the climax where the drums mask the bass. |
| `beats` | A beat grid. Phase 0 measured a steady 132.0 BPM across the whole track and no trace of 120, so a grid is possible. It is only built if you want something locked to the beat. Nothing else depends on it. |

Each feature gets its own smoothing (attack and release times). Slow brightness swells aim for V1's measured 300–400 ms lag. Pulses, flashes and exposure flutter get no added delay, matching V2. The timing of our render is measured with the same script to confirm it.

### 7.2 Default routing

This works like a synth's modulation matrix: a source, a destination and an amount. Amounts are per section in `timeline.toml`. These are starting points, not decisions.

| Source | Destination |
|---|---|
| `level` | Fibre brightness, bloom |
| `pump` | Core brightness and size (breathing). Its peaks are also the default pulse list (§6.8): kick and settle, flashes, arm flares, shape re-forms. |
| `bass` | Flow amount (slow swell) |
| `mid` | Haze density |
| `high`, `air` | Glitter twinkle, spark count, grain |
| `brightness` | Streak length |
| `level` (V2 look) | Softness and bloom: quiet is dark and sharp, loud is bright and soft, as measured in V2 |
| `level_fast` (V2 look) | Whole-frame exposure flutter, no delay |
| `noisiness` | Burst spray, grain |
| `width` | Less `mirror`, more spread. Mono passages look more symmetric, wide ones more organic. |
| `hits` (only the strongest few per section) | Big bursts, larger flashes |
| `silence` | Hard cut to black |
| `chord_change` | Ribbon arrangement shifts in the climax |
| Bar lines (every 4 beats, 1.82 s), V2 look only | Scene change. V2 changes scene about every 2 s. This is the one place a beat grid would be used; see §13. |

---

## 8. Song timeline (proposal)

You said I could place the looks where they suit. This is my placement. Every row is a line in `timeline.toml` and can be swapped. Looks morph into each other. Hard cuts happen where the audio itself cuts out, and inside the V2 look, which is built from cuts in its reference.

The placements are unchanged by the every-frame study. What each look does in its section is rewritten to match how the reference really behaves.

| Time | Section | Look | What it does there |
|---|---|---|---|
| 0:00–0:44 | Intro: mono, sub-heavy pulse | **V4**: sparse strings, small core, mostly black | Mostly black, as before. But V4 is restless, not calm: the fibre shapes re-form and the arms flare on the song's pulses, with black between. Black on the 0:14 and 0:28 dropouts. A texture change at 0:14.6 brings in the stipple and dust. |
| 0:44–1:27 | A: stereo opens, melody enters | **V1**: haze and filaments grow around the core | The smoke kicks and settles on each pulse. Arms flare separately. The frame fills and loosens as the mix widens. |
| 1:27–2:07 | Lift, noise burst at 2:04–2:08 | **V1 denser, with V4 bursts** | Bigger kicks. The short gaps at 1:59.5–2:03.3 flick to black, then the noise burst fires the big spray (one white frame, coloured afterglow) into the breakdown. |
| 2:07–2:47 | Breakdown: filter sweep opens | **V2**: glitter and bokeh behind fixed bars | Changed. It starts as V2 starts: a few sharp specks on black, pulsing. As the filter opens it fills, brightens and softens. The scene changes about every bar, each with its own layout, and churns then settles after each change. |
| 2:47–3:31 | Climax | **V3**: full-frame ribbons | Changed. The ribbon shape is nearly still and flashes on every pulse, blowing out where the ribbons cross, with bigger flashes on the strongest hits and a new arrangement on each chord change. Flashes grow toward the end. Variation at 3:24.6. |
| 3:31–4:08 | Outro fade | **V4** again, thinning to black by 4:05 | As the intro, slowing and thinning. |

Two things for you to weigh, because they follow the references but you may not want them (§13, items 8 and 9): the breakdown would cut between scenes about every bar, and the climax would flash four to five times a second for 44 seconds.

---

## 9. Output and performance

**Rotation rules (16:9 master, 9:16 by turning it 90°):**

1. **No gravity.** Nothing falls or rises. Movement follows the flow, moves toward or away from the camera, or radiates from the core. Measured on V2, the one reference that looked like falling rain: movement has no preferred direction (right 23%, down 25%, left 22%, up 29%).
2. **Both axes always carry structure.** Streaks, glints and bars exist horizontally and vertically, with different strengths, so neither orientation looks sideways.
3. **Each look is matched in its reference's own orientation.** V1, V3 and V4 are portrait clips, so they are judged against the 9:16 view. V2 is landscape, so it is judged against the 16:9 view. Each must still read well the other way.
4. **Keep key action off the far ends of the long axis.** In 9:16 those ends sit under platform captions and buttons.
5. **No baked-in text.** If you want a title, it is added after rotation.
6. **Every review still and draft is delivered in both orientations.**

**Formats (defaults, see §13):**

| Item | Default |
|---|---|
| Master | 30 fps, HEVC 10-bit, high bitrate, original WAV audio. Size: see the options below. |
| Portrait | The master turned 90°, plus a 1080×1920 copy |
| Section exports | Final settings, 10–20 seconds each |

10-bit plus grain is there to stop banding, which is the main quality risk for dark, smooth glows.

**4K or 1080p (both at 30 fps): options**

Recommendation first: **don't choose yet.** The engine is resolution-independent, so the choice costs nothing until the final render. In phase 6, export the same 15 seconds all three ways (a few minutes in total), upload them privately, and pick by eye. My expectation is that option C will be enough (medium confidence).

| | A. 1080p30 | B. 4K30 | C. Render 1080p30, upscale to 4K for YouTube only |
|---|---|---|---|
| Full-song render time (estimate) | 20–40 minutes | 1–2 hours | As A, plus a few minutes |
| Master file size (estimate) | About 0.6 GB | About 1.5 GB | About 0.6 GB, plus the upscaled copy |
| Vertical platforms (Reels, Shorts, TikTok) | Full benefit. Reels is reported to compress 4K uploads down to 1080p, and Shorts is reported to play at 1080p at most. | No visible gain there | Same as A |
| YouTube, 16:9 | Weakest. YouTube's own upload guidance is 8 Mbps for 1080p30 against 35–45 Mbps for 2160p30. Dark grain and smooth glows are what low bitrates smear first. | Best | Gets YouTube's 4K treatment without the long render. No extra real detail. |
| Real extra detail | None | Finer stipple and thinner fibres. Partly cancelled by the deliberate softening in §6.5, since the references themselves are soft 720p. | None |
| Risk | Smeared darks on YouTube | A long render. It runs unattended in resumable chunks, and only after everything is approved live. | The upscale could look slightly softer than B on a large screen |

Confidence: the YouTube bitrates are from YouTube's help page. The Reels, Shorts and TikTok limits come from third-party guides that partly disagree; I found no official maximum. That YouTube also plays 4K uploads back at a higher quality than 1080p uploads is my understanding, not something I verified today. The phase 6 test upload settles all of it for your actual accounts.

**Measured on this Mac (2026-12-03, test script in the session scratchpad):**

| Test | Result |
|---|---|
| Graphics | OpenGL 4.1 running on Metal, Apple A18 Pro. HDR render targets work. |
| 4 million points, 8 flow steps each, into a 4K frame | 63 ms |
| 8 million points, same | 124 ms |
| Reading a 4K frame back | 3–34 ms |
| Hardware encoders in ffmpeg | H.264, HEVC and ProRes all present |

**Estimates (extrapolated from the above, not measured):**

- The song is 7,440 frames at 30 fps. Every figure below is half what it was at 60 fps.
- Measured in phase 1 with the plain test pattern: a 1080p frame takes about 0.1 s, which would make the full song about 12 minutes. The real looks are heavier: the V1 look measured 0.11–0.16 s per 1080p frame in phase 2a, which is 14–20 minutes for the song.
- Final frame at 4K: about 0.45–0.9 s (6 million points × 3 sub-frames, a shader 1.5–3× heavier than the test, plus the lens stage). Whole song: about 1–2 hours.
- Final frame at 1080p: about 0.15–0.3 s (2 million points × 3 sub-frames). Whole song: about 20–40 minutes.
- A 15-second section export: about 1–2 minutes at 1080p, 3.5–7 minutes at 4K.
- Memory: roughly 0.5 GB of GPU buffers at 4K. Frames stream straight to ffmpeg, so memory stays flat. Close other heavy apps during the final render.
- The final renders in chunks per section and is joined afterwards, so heat throttling or an interruption costs only one chunk.

---

## 10. How we check it matches

1. **Your eye is the judge.** For every look I produce side-by-side sheets: reference frame next to our frame, in both orientations.
2. **A scorecard guards against drift.** The same measurements I took from the references are taken from our renders.

| Target (from the references) | V1 | V2 | V3 | V4 |
|---|---|---|---|---|
| Mean brightness (0–1) | 0.14 | 0.25 | 0.39 | 0.10 |
| Share of near-black pixels | 26% | 15% | 0% | 40% |
| Saturation of lit pixels | 0.28 | 0.22 | 0.44 | 0.28 |
| Whole-picture brightness variation (std ÷ mean) | 0.22 | 0.64 | 0.24 | 0.35 |
| Hard changes per second | 4.6, regular | 5–6 exposure pulses; a scene change about every 2 s | 5.3 flashes, regular | 5.0, irregular |
| Frames between hard changes (at 30 fps) | 5–7 | 5–9 | 5–6 | 3–10 |
| Fine structure, frame to next: calm frames | 0.94–0.97 | 0.89–0.95 once a scene has settled | 0.97–0.99 | 0.89–0.94 |
| Fine structure, frame to next: at a change | about 0.82 for 2–3 frames | about 0.42 at a cut, back to 0.89 after 1.2 s | about 0.87 on flash frames | about 0.82 |
| Fine structure left after 0.5 s / 1 s | 0.25 / 0.26 | 0.20 / 0.07 | 0.64 / 0.41 | 0.27 / 0.26 |
| Typical movement (short-sides per second) | 0.135 | 0.153, no net direction | 0.028 | 0.008 |
| Flash shape | flare over 2–3 frames | swing of 0.4–1.9 × the local average | up in 1–2 frames, down in 2–3; floor 0.28, peaks 0.40–0.66 | burst: 1 white frame, 3 frames of afterglow |
| Cross half-arm brightness variation | 0.70–0.97 | n/a | n/a | 0.84–1.09 |
| Cross half-arm absent | 20–34% of frames | n/a | n/a | 30–41% of frames |
| Arm flares per second, width | 0.7–1.5, 8–17 frames | n/a | n/a | about 2, 6–7 frames |
| Vertical pair against horizontal pair | independent | n/a | n/a | independent (r=0.06) |
| Slow brightness behind loudness | 300–400 ms | 0 ms (fast part) | no audio | no audio |
| Sharpness against loudness | no link (r=−0.03) | falls as loudness rises (r=−0.47) | no audio | no audio |
| Left-right / top-bottom mirror similarity | 0.88 / 0.85 | 0.00 / 0.36 overall, up to 0.96 / 0.95 in mirrored scenes | 0.38 / 0.58 | 0.76 / 0.77 |

All of these are measured on our renders with the same script (`refs/motion_study/study.py`), on every frame. Our render is 30 fps like the references, so frame counts compare directly.

3. **A limit you should know about:** I can't watch video in motion or hear the track. I check stills, contact sheets and numbers. Whether the motion feels right and sits with the music is your call on each draft.

---

## 11. Phases

Each phase ends with something you can look at and a yes or no from you.

| Phase | Work | You get | Gate |
|---|---|---|---|
| **0. Setup and audio data** | Project Python environment. `analyze.py`. A grid-fit test for the tempo question. | A plot of every feature over the spectrogram, with the detected dropouts and sections marked. | You confirm the timings match what you hear. |
| **1. Engine skeleton and live window** | GPU setup, fibre points, lens and film stage. The live window with audio, seeking, live editing and pause-to-refine. `still` and `clip` export commands. | A plain test pattern you can play live against the song, and a 10-second export in both orientations. | Live playback is smooth and in sync on your Mac, and export works end to end. |
| **2. Look matching** | Each reference has been studied at every frame (done for all four, 2026-12-04; `refs/motion_study/FINDINGS.md`). One look at a time against its reference. For every look the movement, pulsing and reaction to the song (§6.8) are part of the look, so they are built here, not left for later phases. Order: V1 first, because it is the test of whether this engine can look organic and not computer-generated. Then V4, V3, V2 (V2 needs the glitter system, so it goes last). Colours sampled from the references. Each look is also set moving, so it can be watched in the live window. | Per look: side-by-side sheets against the reference, the scorecard, a short clip, and the look running live. | You see V1 next to its reference before the other looks are built. If it still feels computer-generated, the approach changes there. You approve each look. Expect several rounds; this is where most of the iteration goes. |
| **3. Motion** | Smaller than first planned, because each look's own movement is now built and measured in phase 2. What is left: how one look turns into the next, and V2's scene changes. | The joins between looks running in the live window, both orientations. | The joins feel right. |
| **4. Sound** | Wire the rest of the routing table (pulses are already wired in phase 2). Each look played against its own song section. | The live window with the song, plus one section export per look. | The reaction feels right to you. |
| **5. Full song** | Timeline, morphs, dropout cuts, riser burst, chord changes. | The whole song live. You give notes by timestamp, or edit `timeline.toml` yourself and watch it change. | You sign off the edit. |
| **6. Final** | Export the same 15 seconds as 1080p30, 4K30 and upscaled 4K. Upload them privately to your target platforms to see what compression does to grain and dark detail. Choose the size. Then the full render in chunks. | Master, portrait version, platform copies. | Done. |

---

## 12. Risks

| Risk | Handling |
|---|---|
| It looks computer-generated instead of photographed. | The lens and film stage, HDR light, random sampling and deliberate softness exist for this. Phase 2 is gated on your eye, not on numbers. |
| Platform compression crushes grain and dark gradients. | Test upload before the final render (phase 6). Grain strength is one setting. |
| Banding in dark glows. | 10-bit output plus grain. |
| A look reads sideways in one orientation. | Rotation rules in §9, and every review in both orientations. |
| The live view looks thinner than the final and gets judged unfairly. | Pause-to-refine shows export density for any frame, and section exports show true motion blur (§5.1). |
| Live playback can't hold the frame rate once a look gets heavy. | The live point count is one setting. At 30 fps each frame has 33 ms, twice what the live tier was tuned for (§5.1). |
| Stipple shimmers or boils. | Points keep fixed identities. Only blur and shutter jitter change per frame. |
| V2 may be real footage and hard to fake. | Flake model with facing-direction flashes, irregular shapes and real depth of field. If it falls short you'll see it at the phase 2 gate, before anything depends on it. |
| Apple has deprecated OpenGL. | It works today on this macOS (tested). This is a one-off render, not a product. |
| Package downloads are blocked in my sandbox right now. | Phase 0 needs your approval for one install (numpy, librosa, moderngl, glfw, sounddevice, pillow; about 0.5 GB on disk). |
| The references flash faster than accessibility guidance allows. V3 flashes the whole frame 5.3 times a second and V2 flutters as fast; the common guideline (WCAG) is no more than three large flashes a second, because faster flashing can trigger seizures in photosensitive viewers. | Flash depth and rate are settings per look. Matching the references is the default; you decide whether to soften it (§13, item 9). |
| The file's tempo marker says 120 but the audio measures a steady 132.0 BPM. | Phase 0 found no trace of a 120 grid in the audio, so 132.0 is used if a beat grid is ever wanted. Everything else runs on measured envelopes. |

---

## 13. Decisions that are yours

Defaults are what I'll use unless you say otherwise.

| # | Decision | Default |
|---|---|---|
| 1 | Does "flip" mean rotating one video 90°? | Yes. If you'd rather have each orientation rendered natively, that is one setting and a second render, and rule 2 in §9 can relax. |
| 2 | Final size: 1080p30, 4K30, or 1080p30 upscaled for YouTube | Decide in phase 6 from a three-way test upload (§9). Frame rate is 30 fps (item 11). |
| 3 | Which look plays in which section | The table in §8. |
| 4 | V2's colours. Its reference is warm (red-orange, then yellow-olive) for about 60% of its length, and you described the target as cold. | Use only V2's violet, green and blue scenes. |
| 5 | How present the cross is | Partial and occasional, per your note. |
| 6 | Anything locked to the beat? | Pulses come from the song's own measured pulse, not a grid. One exception follows from item 8. |
| 7 | Title or text | None. |
| 8 | In the V2 section, cut between scenes about every bar, as the reference does? | Yes, on bar lines (every 1.82 s), which needs the 132 BPM grid for that one purpose. The other choice is a single continuous scene. |
| 9 | Flash as hard and as often as the references? V3 would flash on every pulse of the climax, four to five times a second for 44 seconds. | Yes, matched to the references. Depth and rate are settings; say if you want it gentler. |
| 10 | V4 for the intro and outro now that it has turned out restless, not calm? | Keep it. It is still the darkest and sparsest look. |
| 11 | Frame rate | **30 fps, decided by you on 2026-12-04.** The references are 30 fps files with a new picture on every frame (no sign of 24 fps). The builder's settings file still says 60 and is switched at the V1 review, so its current work is not interrupted. A V1 clip at both 30 and 60 is being exported so you can confirm by eye. |

---

### Assumed for you overnight, 2026-12-04 (you asked for a full render and patches by morning; overrule any of these)

| | Assumption | Why |
|---|---|---|
| a | V4 = round r04 | You called it the best of the rounds. |
| b | V4 has a bass layer (light and a size swell), on by default, with a switch | Your idea; r04's shapes are timed by the bass already, but nothing swelled with it. |
| c | "Flip" = the 16:9 master plus a 9:16 view of the same master | As every test clip so far. |
| d | Tonight's full render is 1080p30 | Fastest. 4K stays open. |
| e | V2 uses the cold end of its reference's colours; a warm alternative patch is rendered | Your brief says "cold, electronic". |
| f | V3 flashes as its reference does, on the song's pulses; a calmer alternative patch is rendered | The flashing is what V3 is. |
| g | No random off-centre events outside V1 | Your verdict on r10. |

---

## 14. Research note and sources

I did not run a full deep-research pass. The open questions in this plan are about matching a look, and they get answered by building and comparing in phase 2, not by reading. I did look up current platform limits for the 4K vs 1080p question:

- [YouTube recommended upload encoding settings](https://support.google.com/youtube/answer/1722171?hl=en) (official)
- [Instagram help: Reels resolution and size](https://help.instagram.com/1038071743007909) (official; states minimums only)
- [SocialPilot: Instagram video sizes 2026](https://www.socialpilot.co/blog/instagram-video-size) (third party)
- [ShortSync: YouTube Shorts upload requirements 2026](https://shortsync.app/resources/youtube-shorts-upload-requirements-2026) (third party)

One thing research could add: if you know who made the reference clips, their own notes on tools and technique would sharpen phase 2.
