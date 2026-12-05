# Phase 1 report: engine skeleton and live window

**Written:** 2026-12-04 00:58 IST · **Builder session** · Spec: `PLAN.md` §11 row 1, with §5, §5.1, §6 and §9, plus the reviewer's Phase 1 message.

## Deliverables

| Deliverable | Status | Evidence |
|---|---|---|
| `engine.py` shared by `live.py` and `render.py`; `params.py`; every setting (incl. quality tiers) in `timeline.toml` | Met | `viz/engine.py`, `viz/params.py`, `viz/timeline.toml`, `viz/shaders/` (12 files) |
| Silence threshold moved to `timeline.toml`; `analyze.py` stores `level_fast` | Met | `features.npz` key `level_fast` (10 ms RMS); intervals derived in `params.py` |
| `live.py`: song in sync, §5.1 controls, reload, 16:9/9:16, pause-to-refine, time from audio stream | Met; motion and sync by eye and ear not verified (user) | `out/phase1/live_smoke.txt`, `out/phase1/audio_clock.txt` |
| `live.py --benchmark SECONDS --start T` with lens stage timed separately; live point count chosen | Met | `out/phase1/benchmark.txt`, `out/phase1/benchmark_sweep.txt` |
| `render.py still T --both`, `render.py clip A B` (HEVC 10-bit, 60 fps, audio muxed), ffprobe pixel format | Met | `still_33.000_1080p_{16x9,9x16}.png`, `clip_16.000_26.000_1080p_{16x9,9x16}.mp4` |
| Stateless: same still twice byte-identical; clip frame N = still | Met | `out/phase1/checks.txt` |
| Resolution independence 960×540 vs 1920×1080 | Met in linear light; 3.3% display-mean gap explained below | `out/phase1/resolution_540_vs_1080.png` |
| Pause-to-refine convergence | Met (bit-exact at final density) | `out/phase1/refine_convergence.png` |
| Sync on exported clip within one frame | Met: 15/15 flashes, worst 7.9 ms | `out/phase1/sync.txt`, `sync_9x16.txt` |
| 10 s export both orientations + contact sheet | Met | `clip_…_16x9.mp4`, `clip_…_9x16.mp4`, `…_contact.jpg` |
| Peak memory: 1080p clip render and benchmark | Met | below |

All paths are under `out/phase1/` unless stated.

## Commands (run from `viz/`)

```bash
cd "/Users/amoghshet/Documents/TMG Viz/viz"
../.venv/bin/python analyze.py "/Users/amoghshet/Library/Mobile Documents/com~apple~CloudDocs/Music/Mo/Dysthymic [LP]/6. Today's Modern Graves.wav" features.npz ../out/phase0/features_overview.png timeline.toml
../.venv/bin/python live.py --start 0
../.venv/bin/python live.py --benchmark 20 --start 30
../.venv/bin/python render.py still 33.0 --both
/usr/bin/time -l ../.venv/bin/python render.py clip 16 26 --both --dump-frame 150
../.venv/bin/python dev/phase1_checks.py 18.5 ../out/phase1/clip_16.000_26.000_1080p_16x9.mp4 ../out/phase1/clip_16.000_26.000_1080p_9x16.mp4 16 150
../.venv/bin/python dev/phase1_sync.py ../out/phase1/clip_16.000_26.000_1080p_16x9.mp4 16
../.venv/bin/python dev/phase1_live_smoke.py 18.5
../.venv/bin/python dev/phase1_audio_clock.py
ffprobe -v error -show_entries stream=codec_name,profile,pix_fmt,width,height,r_frame_rate,nb_frames,color_space,color_transfer,color_primaries -of compact ../out/phase1/clip_16.000_26.000_1080p_16x9.mp4
```

## 1. How it is built

**Frame pipeline (`engine.py`):** `begin(frame)` → `add_points(n)` (one or more calls) → `finish()`.
- Points are additive 1-pixel white points into an **RGBA32F** accumulation target. 16F loses whole counts above 2048 per pixel, which would break convergence. Points keep fixed identities by id. Each `add_points` call continues the id sequence, so refinement converges exactly on the final frame.
- `resolve` scales counts by `exposure × W×H / points_drawn` and adds the core. Mean light therefore doesn't depend on resolution or point count.
- Lens and film chain, in the §6.5 order: bloom (3 Gaussian radii in frame-height units, each blurred at a pyramid level chosen so the kernel stays 2–4 px) → streaks H and V (bright-pass into buffers with 256 texels per frame height along the axis, 9 binomial passes, exponential weighting by `h_length`/`v_length`) → fringe (radial R/B scale) → soften (Gaussian, sigma in frame-height units) → vignette → highlight roll-off (exponential tone curve plus mix to white) → sRGB encode → colour ramp (luminance → colour; neutral grey here) → grain (value noise, cell size in frame-height units, per frame, stronger in shadows) → dust specks → hairlines on both axes.
- All sizes are fractions of frame height (§6). Every random element is a hash of point id, pixel cell or frame index, so a frame depends only on its time.

**Statelessness and smoothing (`params.py`):** attack/release followers run over the whole 300 Hz feature series when settings load (0.17 s), and again on reload. A frame only interpolates at its own time.
- `width`, `brightness` and `noisiness` are energy-weighted: smooth(x·level²)/smooth(level²). The pump troughs and the noise floor can't dominate, as asked.
- Silence intervals come from `level_fast` using `[silence] threshold_db = -50`, `min_length = 0.05`.
- Flash = max over selected hits of strength·exp(−dt/decay). Selected hits are those at or above the `min_percentile = 95` of strengths, which gives 50 hits over the song.

**Frame time:** video frame g is shown from g/60 to (g+1)/60 and samples the middle of that interval, (g+0.5)/60. Motion blur centres on that time. That is why flashes land within ±8 ms (half a frame) instead of 0 to +16.7 ms.

**Live (`live.py`):**
- Audio plays through a sounddevice callback stream. Song time = the sample index at the last buffer's DAC time plus the stream clock since then, so the picture follows the audio device, plus `display_latency` (one refresh, a setting).
- Keys: space, ←/→ (5 s), click the bar at the bottom, 1–6 for the sections at 0:44.0, 1:27.5, 2:07.5, 2:47.5 and 3:31.5 (`[[sections]]`), V for 16:9 ↔ 9:16, Esc.
- Pause-to-refine adds live-tier batches until the final tier's density (8 passes).
- Mtimes of `timeline.toml` and `shaders/*` are checked every 0.25 s.

**Export (`render.py`):**
- Standalone context, same engine. Frames go out as rgb48le (16-bit) to ffmpeg `hevc_videotoolbox` Main10 p010le at 40 Mbit/s with ALAC audio cut sample-accurately from the WAV.
- With `--both`, a second ffmpeg gets the same frame turned 90° clockwise, so the frame is rendered once for both files.
- Tagged bt709 (VUI written with `hevc_metadata`, because videotoolbox ignores `-color_*`).

## 2. Measurements

**ffprobe** (both files): `hevc, profile=Main 10, pix_fmt=yuv420p10le, 1920x1080 / 1080x1920, r_frame_rate=60/1, nb_frames=600, duration=10.000, color_space/transfer/primaries=bt709, range=tv`; audio `alac 44100 Hz stereo, 10.000 s`; 52 MB each (42 Mbit/s).

**Stateless** (`checks.txt`):
- Still at 18.5 s rendered in two separate processes: 16:9 PNG, 9:16 PNG and float `.npy` are each byte-identical (sha256 `b1f02e1e…`, `c1b4722b…`, `c122b8c2…`).
- Clip frame 150 (global frame 1110, rendered inside the 600-frame clip run) against the still at 18.5 s: the float frame is identical and the 8-bit PNG is byte-identical.
- The decoded HEVC frame against the still gives PSNR 37.9 dB, which is encoding loss only.

**Resolution independence:**

| | 960×540 | 1920×1080 |
|---|---|---|
| Mean light before tone mapping (linear) | 0.02593 | 0.02595 |
| Mean display value | 0.0990 | 0.1023 (ratio 0.967) |
| Near-black share (<0.1) | 0.736 | 0.741 (1080p downscaled to 540) |
| Correlation, blurred σ 1 / 3 px | 0.9951 / 0.9981 | |

- The light is the same.
- The 3.3% display gap comes from the strings: they're thinner than a pixel, and points can't be smaller than 1 px. At 540p each string lands in half as many pixels, each twice as bright, and the tone curve and sRGB encoding then make the display mean differ. With every lens stage off, the gap is 47%. With neutral settings, soften and bloom reduce it to 3.3%.
- Side-by-side: `resolution_540_vs_1080.png`. It looks like the same picture, softer at 540.

**Pause-to-refine** (1280×720; live 230,400 points per pass, final 1,843,200):

| points | rms vs final tier | rms vs 16× denser reference |
|---|---|---|
| 0.23M | 0.0257 | 0.0274 |
| 0.46M | 0.0164 | 0.0188 |
| 0.92M | 0.0094 | 0.0131 |
| 1.38M | 0.0054 | 0.0105 |
| 1.84M (8 passes) | **0.0000** (bit-identical to the final-tier frame) | 0.0090 |

In the live window, refining to final density took 0.06–0.14 s (`live_smoke.txt`).

**Sync** (`sync.txt`, from the mp4 alone: per-frame mean grey jumps against librosa onsets of the clip's own audio track at hop 64, 1.5 ms):
- 17 jumps detected. **All 15 expected flashes are found**, and each sits within one frame of an audio onset: median −1.7 ms, mean |offset| 3.8 ms, worst −7.9 ms.
- The other 2 jumps are the picture returning after the short silence cuts at 22.76 s and 24.56 s, as designed.
- Same result in the 9:16 file.

**Benchmark** (`benchmark.txt`, render 1280×720, Retina window 1920×1080, vsync off, 1200 frames each):

| Stage, ms (median / p95 / worst) | from 0:30 | from 2:30 |
|---|---|---|
| params (CPU) | 0.06 / 0.11 / 0.29 | 0.06 / 0.10 / 0.43 |
| points (GPU, 230k) | 0.84 / 2.43 / 4.57 | 1.03 / 2.60 / 4.12 |
| **lens stage (GPU)** | **4.83 / 5.90 / 7.35** | **5.23 / 6.55 / 20.38** |
| present (GPU) | 0.43 / 0.57 / 9.90 | 0.44 / 0.92 / 38.11 |
| frame, CPU+GPU serialised | 8.99 / 10.92 / 18.59 | 10.10 / 11.69 / 48.99 |
| frame interval, as the live loop runs | 8.95 / 12.53 / 22.67 | 9.45 / 13.96 / 17.22 |
| frames over 16.67 ms | 0.1% | 0.6% |

- **The lens stage costs about 5 ms of GPU time at 720p.** That's the number §5.1 was missing, and it is now the biggest single cost of a live frame.
- The CPU-side overhead (about 45 small passes driven from Python) adds about 3 ms.
- GPU timer queries on this tile-based GPU vary with clock state. Treat per-stage numbers as ±30%.

**Live tier choice: 720p, `points_per_pixel = 0.25` (230,400 points).**
- Sweep (`benchmark_sweep.txt`, two runs each, machine warm after renders): 0.25 → 0.2–2.2% of frames over budget; 0.5 → 24–31% over; 0.75 → 36–47% over.
- An earlier sweep on a cooler machine had 0.5 at 0.5% over, so heat decides between them. I picked 0.25 for margin.
- The cost is a thinner, grainier live picture (§5.1 says so). Pause-to-refine shows final density in about 0.1 s.

**Export speed:** a 1080p clip renders at 99–110 ms per frame with 4.1M points (`clip_render.txt`). Extrapolated, a full-song 1080p render would take about 25–27 min, under the plan's 40–75 min estimate. Phase 2 will make shaders heavier.

**Memory:**

| Run | Peak |
|---|---|
| 1080p clip render (both orientations) | Python 216 MB RSS, largest ffmpeg child 109 MB, peak memory footprint 541 MB (`/usr/bin/time -l`; footprint includes GPU allocations); engine textures 147 MB |
| Benchmark (720p) | 133–143 MB RSS; engine textures 82 MB |
| Live window | same engine as the benchmark, plus the song in RAM (87 MB float32) |

**Audio clock** (`audio_clock.txt`, song samples replaced by silence, so nothing audible played):
- Song time against wall time has slope 1.00002 and residual jitter 0.02 ms rms (max 0.30 ms).
- One backward step of under 0.3 ms happened when a new buffer timestamp arrived.
- Seek lands exactly. Pause holds the time still.

**Lens chain present** (`lens_stages.png`, each stage switched off in turn; difference ×8):

| Stage off | Pixels changed | Mean abs difference |
|---|---|---|
| bloom | 85.9% | 0.0347 |
| streaks | 4.8% | 0.0008 |
| fringe | 28.1% | 0.0039 |
| soften | 28.7% | 0.0179 |
| vignette | 45.0% | 0.0058 |
| ramp | 62.5% | 0.0125 |
| grain | 90.3% | 0.0096 |
| dust | 0.1% | 0.00003 |
| hairlines | 0.3% | 0.00005 |
| roll-off white | 0.0% | 0 |

The roll-off's mix to white can't show with neutral white light, because it only desaturates coloured highlights. It becomes active once Phase 2 adds colour.

## 3. What the user should try in the live window

Run:

```bash
cd "/Users/amoghshet/Documents/TMG Viz/viz" && ../.venv/bin/python live.py --start 14
```

The window opens paused at 0:14.

1. **Space** to play. The flashes should land on the strongest hits around 0:16–0:26. If the picture feels late or early, change `[live] display_latency` (default 0.0167 s) and save. It reloads while playing.
2. Watch **0:14.1–0:14.6** and **0:28.1–0:29.1**: the light should cut to black. Grain stays on during cuts while `[silence] film_through_cut = true`.
3. **←/→** and clicks on the bottom bar: the picture should follow the jump at once.
4. **Pause** anywhere. The orange bar means it's refining. Within about 0.1 s the frame turns to final density (the title says "paused, final density").
5. **V**: switches to the 9:16 view (the master turned clockwise).
6. **1–6** jump to the sections.
7. Edit `timeline.toml` (e.g. `[pattern] flow = 0.15`) and save: the picture changes within a second. A typo prints an error in the terminal and keeps the last good state.
8. Judge smoothness. If it stutters, lower `[quality.live] points_per_pixel` or `height`.

The picture is a neutral test pattern (white strings, a core, the lens chain at modest settings), not a look.

## 4. Not verified

- How playback looks and sounds: smoothness at 60 fps with vsync on, perceived sync, audio dropouts. I opened the window from the shell, let it refine and reload, and closed it, but never played audio aloud.
- Behaviour on an external display or under `glfw` focus changes.
- The live window has no automated test of the keys or mouse. Their handlers call the same `seek`/`toggle` that `audio_clock.txt` exercises.

## 5. Deviations from PLAN.md, with reasons

1. **Motion blur: each point gets its own fixed time offset inside the shutter (`[pattern] shutter = 0.5` frame), not a sum of a few discrete sub-frames** (§6.1). It's the same integral sampled once per point instead of at 3 fixed times: no ghost steps, no extra cost, and still stateless. Because it's free, **the live tier has motion blur too** (§5.1's table says live has none). That keeps live and final the same apart from density, and is why refinement converges bit-exactly.
2. **Depth-of-field jitter** (`focus_blur`, default 0) is fixed per point, not per sub-frame, for the same reason. It's untested at non-zero values until Phase 2.
3. **Reload errors don't stop the live window.** It prints the error and keeps the last good state. This is a deliberate exception to fail-fast: a half-saved file shouldn't end a session. Export commands do fail fast.
4. Audio in exports is **ALAC** (lossless) inside mp4 rather than raw PCM (§9 says "original WAV audio"). The samples are the same; mp4 can't carry PCM.
5. Exports use the sRGB curve but are **tagged bt709**, which is the usual practice. Phase 6's test uploads will show whether platforms shift the darks.

## 6. Settings I had to add (not fixed by the references or the plan; defaults neutral)

All in `timeline.toml`. Phase 2 sets the look values from the references.
- `[silence] film_through_cut = true`: whether grain, dust and hairlines stay on during a cut to black.
- `[live] display_latency = 0.0167`.
- `[flash] min_percentile / decay / exposure_gain / core_gain`: the test flash.
- `[pattern]` values and every `[lens.*]` value are neutral placeholders: bloom `[0.12, 0.06, 0.03]`, streak lengths 0.3/0.2, fringe 0.002, soften 0.0007, vignette 0.35, grain 0.025, dust 0.15, hairline 0.06, grey ramp.
- `[smoothing]` attack/release defaults (0.1/0.3 s for levels) are placeholders for Phase 4's lag measurement.

## 7. Open questions for Phase 2

1. **The colour ramp removes fringe colour.** §6.5 puts fringing (3) before the colour ramp (7). The ramp maps luminance to colour, so at full strength any colour from fringing (or other chroma) is replaced; `lens_stages.png` shows magenta/green fringes disappearing. To keep V1's "rainbow arm", either fringe after the ramp or make the ramp keep chroma. That's a plan-order question, so I haven't changed it.
2. **Resolution independence in display space** (the 3.3% above) depends on soften/bloom covering sub-pixel features. If Phase 2 looks need hair-thin fibres, the soften sigma should be at least ~1 px at the lowest resolution used for review (0.0019 at 540p), or reviews should use one fixed size.
3. The lens stage (about 5 ms at 720p) is likely to grow in Phase 2. If live smoothness suffers, the cheapest levers are a lower live height (e.g. 540) or running the live window at 30 fps. Both are settings.
