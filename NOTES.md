# TMG Viz: working log (append-only)

## 2026-12-03 (backfilled; times approximate)
- Analysed `6. Today's Modern Graves.wav` (Mo, *Dysthymic* LP track 6). Output: `TMG_analysis.md`, `tmg_spectrogram.png`.
- Key results: F minor with a Phrygian F/G♭ rub; ~132 BPM detected vs a "Tempo: 120.0" DAW marker (**unresolved**); sections 0:00 / 0:44 / 1:27 / 2:07 / 2:47 / 3:31 / end 4:08; −7.2 LUFS, +1.1 dBTP.
- Env: pyenv 3.10 scipy crashes (dyld `__thread_bss`). Use a Homebrew python3.13 venv. Scratchpad venv/scripts: `/private/tmp/claude-501/s/910927710571/scratchpad/` (may be cleared).

## 2026-12-03 23:30 IST
- Context compacted. Reoriented from `TMG_analysis.md` + memory note.
- User asked whether `~/.claude/CLAUDE.md` was read. It was loaded, but the timestamped append-only log rule hadn't been followed. Created this file.
- Open: tempo 120 vs 132. Next step likely the visualiser (folder name); not requested yet.

## 2026-12-03 23:34 IST
- User fixed the truncated "Always maintain" line in CLAUDE.md (it was a typo).
- Analysed 4 reference visualiser clips from ~/Downloads (V1 nebula cross, V2 bokeh rain, V3 silk ribbons, V4 prism cross). Output: `VISUALISER_refs_analysis.md`, frames in `refs/`.
- Findings: additive light on black, centred anamorphic cross (V1/V4), audio drives brightness with a 200–300 ms smoothed lag (not transients). Refs are cool violet vs the album's ember orange, so the palette is open.
- Scripts: /private/tmp/claude-501/s/336282997997/scratchpad/{m.py,p.py}; scratchpad videos v1–v4.mp4 are symlinks to the Downloads files. Audio has to go through ffmpeg → wav before librosa.
- Open: palette, aspect ratio, render path (proposed offline GLSL), tempo 120 vs 132.

## 2026-12-03 23:52 IST
- User rejected my palette pushback (ember orange): "Do not make creative choices for me unless I ask you to." Refs are the spec. Saved to memory (creative-decisions-are-users, tmg-visualiser-brief).
- User's brief: visualiser for TMG that looks very close to the 4 refs (grungy, cold, electronic); different looks per song section; one video usable as 16:9 and 9:16 by flipping (I read this as a 90° rotation; unconfirmed); mix hypersymmetry (cross, sparkles) with organic asymmetric nebula flow; don't lean on the cross.
- Wrote `PLAN.md` (offline Python + OpenGL 4.1/moderngl + GLSL + ffmpeg; additive point "fibre cloud" + glitter/bokeh + lens/film stage; stateless frames; all art decisions in timeline.toml; 7 phases with user gates).
- Close-up study of refs: V1 cross is partly a quadrant seam and often partial (L shape); V4 = strings + dotted horizon + straight-ray bursts + visible stipple; V2 sparks are irregular flakes, may be real footage. New frames: refs/texture_crops_2x.jpg, v1_seq.jpg, v4_burst_seq.jpg.
- Spike (ctypes → OpenGL.framework, no packages): GL 4.1 Metal on A18 Pro works on macOS 27.0.1; RGBA16F FBO ok; 4M points × 8 flow steps → 63 ms at 3840×2160 (8M → 124 ms); 4K 8-bit readback 3–34 ms; ffmpeg has h264/hevc/prores videotoolbox. Script: /private/tmp/claude-501/s/610200751643/scratchpad/spike2.py
- pip is blocked by the sandbox proxy this session (connection refused); moderngl not installed yet. Old venv still at /private/tmp/claude-501/s/910927710571/scratchpad/venv (no moderngl).
- Open (user's decisions, PLAN.md §13): flip = rotate?, fps/size, section→look table, V2 warm colours, cross presence, tempo, text. Waiting for go-ahead on Phase 0.

## 2026-12-03 23:55 IST
- User follow-up: wants to see it running live before exporting (no blind multi-hour renders); final is 60 fps, asked for options on 4K60 vs 1080p60; allowed /deep-research with Opus 5.5 subagents only, if needed.
- PLAN.md revised: one engine, two outputs (live window via glfw + sounddevice, export via ffmpeg); §5.1 live preview (seek, live reload of timeline.toml/shaders, pause-to-refine, quality tiers); §9 options A 1080p60 / B 4K60 / C 1080p60 upscaled to 4K for YouTube, recommendation = defer to a three-way 15 s test upload in phase 6; estimates redone for 60 fps (14,880 frames: 1080p ≈ 40–75 min, 4K ≈ 2–4 h, extrapolated).
- Research: did 3 web searches instead of deep-research. YouTube official upload bitrates: 1080p60 = 12 Mbps, 2160p60 = 53–68 Mbps. Reels official page gives minimums only (30 fps, 720 px); third-party guides say 4K is compressed to 1080p. Shorts/TikTok maxima unconfirmed.
- Live budget from spike: 1M points = 13 ms → ~0.7M points at 60 fps, ~1.5M at 30 fps (lens stage not measured yet).
- Still waiting on: go-ahead for Phase 0 (needs network for pip install), and PLAN.md §13 decisions.

## 2026-12-03 23:59 IST (planning/reviewer session)
- User's build instruction: a child session on Opus 5.5 (high effort, at most xhigh) builds the visualiser phase by phase per PLAN.md; after each phase it reports back; this session (Fable) checks the outputs and, if fine, tells it to proceed.
- Started child session "Build TMG visualiser (phased)" — id local_d9b8f41d-8999-4840-ab62-16c79bdd820a, name tmg-viz-build, model claude-opus-5-5, effort high, fresh context, same folder. Brief: Phase 0 only, then stop; report file reports/phase_N.md; child owns viz/, out/, reports/, .venv/ and appends here; PLAN.md is read-only for it.
- Copied scratch scripts into viz/dev/ (gl_spike.py, ref_metrics.py, ref_flash_periodicity.py, song_stats.py, song_tempo_bass.py) so they survive scratchpad cleanup.
- Reviewer duty per phase: read reports/phase_N.md, re-run its commands, look at the stills/plots, compare against PLAN.md deliverables and the refs; then send "proceed" + next-phase instructions via SendMessage to the session id above. Things only the user can judge (motion feel, sync by ear) get flagged to the user, not approved by me.

## 2026-12-04 00:11 IST (builder session, Phase 0)
- Phase 0 done; report `reports/phase_0.md`. Waiting for reviewer before Phase 1.
- `.venv` (Homebrew 3.13, 449 MB) built; pip reached the network this time. Pins in `viz/requirements.txt` (librosa 1.0.1, moderngl 5.13.0, numpy 2.5.5).
- moderngl standalone GL 4.1 Metal OK, RGBA16F keeps >1. Port `viz/dev/gl_spike_moderngl.py`: 4K 4M pts 59 ms (orig 63; ctypes rerun today 59). Frame pixel-identical to ctypes spike.
- `viz/analyze.py` → `viz/features.npz`: 300 Hz (hop 147 @44.1k, 5 samples per 60 fps frame), unsmoothed, centred windows, zero-phase filters. 78 s, peak RSS 1.78 GB.
- Findings vs TMG_analysis.md: dropouts 0:14.1 (523 ms) and 0:28.1/0:28.6 (not 0:24; 0:24.5 is a 57 ms dip); 1:59.5–2:03.2 are short ~90 ms gaps; noise burst 2:04–2:08. Breakdown chord steps every 3.62 s (not 4 s), loop D#-C#-A#-F; also present in A and lift; climax detection partial. Section detector finds 4-bar phrases (7.3 s); misses 0:14.6.
- Tempo evidence: 132.0 BPM steady (hit coherence R 0.25 vs 0.02 at 120; autocorr 0.75 at 1.818/3.636 s vs ~0 at 2/4 s; chord period 3.62 s). 120 marker doesn't describe the audio. No tempo chosen.
- Open: silence threshold → timeline.toml?; band edges stay in analyze.py?

## 2026-12-04 00:25 IST (reviewer session) — Phase 0 review: PASS
- Read reports/phase_0.md, looked at out/phase0/features_overview.png, and re-checked independently from the WAV with my own script: silence intervals match the stored ones; RMS-flux autocorrelation is +0.53/+0.42/+0.25 at 4/8/16 beats of 132 BPM vs +0.06/+0.02/+0.04 for 120; breakdown chord step median 3.622 s; noise burst 2:04–2:08. features.npz: 300 Hz, 74,401 samples, all finite.
- Phase 0 corrected my earlier analysis: second dropout is 0:28.1–0:29.1 (not 0:24); tempo is a steady 132.0 BPM; chord steps 3.62 s (not 4); noise burst 2:04–2:08 (not ~2:00). Updated PLAN.md §7.1, §8, §12, §13; appended corrections to TMG_analysis.md; updated memory tmg-track-analysis.
- Answers to builder's open questions: (1) silence threshold + minimum length move to timeline.toml, analyze.py stores the fast level curve; (2) band edges and window constants stay in analyze.py; (3) section times in timeline.toml are set by hand (0:44.0, 1:27.5, 2:07.5, 2:47.5, 3:31.5), section_t is reference only.
- Sent go-ahead for Phase 1 (engine skeleton + live window) with extra checks: live.py --benchmark, determinism test, sync test on an exported clip, refine-convergence stills, lens-stage timing.

## 2026-12-04 00:39 IST (reviewer session) — user feedback while watching Phase 1 run
- User saw the Phase 1 test pattern (evenly spaced white strings + core) live and in stills, and worried it was the intended design: "very bland", "very simple", "still feels very computer generated"; lacks the references' "grit", "texture", "unpredictability", "organic liveliness". Answer given: it is the plumbing test pattern, deliberately not a look; look matching is Phase 2.
- **User likes one thing, in their words "the dithering slash cross glow ... as a texture"**: the blocky, cross-hatched glow behind the lines (streak filter on both axes plus grain) visible in the hit-flash still. Complaint: it lasts one frame and is too faint to notice live. Images they pointed at are saved in refs/user_feedback_2026-12-04/ (file 3 is the one with the texture).
- To carry into the Phase 2 brief: (a) that texture should be sustained and clearly visible in motion, not a one-frame flash artefact; (b) the main thing to beat is the clean, regular, computer-generated feel: irregular seeding, turbulence at several scales, uneven density, depth and defocus, dust and grain; (c) the user must see one look next to its reference early, before more is built on the approach.

## 2026-12-04 00:58 IST (builder session, Phase 1)
- Phase 1 done; report `reports/phase_1.md`. Waiting for reviewer before Phase 2.
- Built viz/engine.py (points→RGBA32F accum, resolve, bloom/streak/fringe/soften/vignette/rolloff/ramp/grain/dust/hairline), params.py (whole-song attack/release at load, energy-weighted width/brightness/noisiness, silence from level_fast + toml threshold, flash from top-5% hits), live.py (sounddevice clock, keys, reload, 9:16 view, refine, --benchmark), render.py (still/clip, HEVC Main10 p010 + ALAC, 9:16 via second ffmpeg), timeline.toml, shaders/.
- analyze.py now stores level_fast (10 ms RMS) instead of silence intervals; plot takes timeline.toml for shading.
- Proofs: stills byte-identical across processes; clip frame 150 == still 18.5 (float + PNG); refine bit-exact at final density; 540 vs 1080 linear mean 0.02593/0.02595 (display 3.3% gap from sub-pixel strings + tone curve); sync 15/15 flashes within ±7.9 ms (frame samples mid-interval).
- Benchmark 720p: lens stage ≈5 ms GPU; live tier set to 0.25 ppp (230k pts), 0.1–0.6% frames over 16.7 ms; 0.5 ppp failed 24–31% when warm. 1080p export 99–110 ms/frame (4.1M pts). Clip render peak 216 MB RSS + ffmpeg 109 MB, footprint 541 MB.
- Deviations: per-point stochastic shutter instead of discrete sub-frames (live gets motion blur too); reload errors keep last good state; ALAC audio; bt709 tags.
- Open for Phase 2: ramp (after fringe in §6.5) removes fringe chroma; soften ≥1 px at review res for display-space consistency; lens cost.

## 2026-12-04 00:59 IST (reviewer session) — Phase 1 review: PASS
- Read reports/phase_1.md, timeline.toml, params.py; viewed lens_stages.png and refine_convergence.png.
- Re-ran independently: still at 152.25 s rendered in two processes and in a different order → identical sha256; still at 18.5 s matches the builder's hash (b1f02e1e…). My own sync check on the exported clip (frame brightness jumps vs hits_t from features.npz): 15/15 flashes found, offsets +1.7 to +15.0 ms, all inside one 16.7 ms frame. Cuts to black confirmed at 22.70–22.76 and 24.51–24.56 s.
- Accepted deviations: per-point shutter time for motion blur (live has blur too), RGBA32F accumulation, ALAC audio in mp4, live window keeps last good state on a reload error.
- Measured: lens stage ≈ 5 ms at 720p; live tier = 720p at 0.25 points/pixel (230k points), final = 2 points/pixel; 1080p test-pattern frame ≈ 0.1 s (full song ≈ 25 min before looks get heavier).
- PLAN.md updated: status, §2 item 8 (user feedback), §5.1 measured speed, §6.1 motion blur, §6.7 colour carried by the light, §9 estimate, §11 Phase 2 now goes V1 first with a user gate before the other looks.
- Decision on builder's Q1 (ramp wipes fringe colour): light carries colour from the references from the start; final ramp stays as an optional grade; where both are on, fringe goes after the ramp.
- Phase 2a brief sent: V1 look only, stills + clip + live, with the user's feedback; then stop for review and the user's eye. Raising the builder's effort to xhigh for look matching (user allowed up to that).

## 2026-12-04 01:37 IST (reviewer session) — user notes on V1 rounds; frame-by-frame study of V1
- User, watching the builder's V1 rounds (round 15 at the time): (1) the cross line stays the same, but in the reference it pulses and changes intensity like a lens flare; (2) the nebula is "nondescript", "colloidal" shapes "just wiggling around" instead of fluid and smoke-like; (3) it moves a little too fast. Asked whether these are tests or the final Phase 2 look, and whether I looked through the references properly or skipped frames and inferred.
- Honest answer: I had skipped frames (about 1 fps contact sheets, a few stills, two 5–6 fps strips, plus numbers). So I studied V1 at all 412 frames. Scripts + pictures: refs/motion_study/ (motion_study.py, holds.py, *_24_consecutive_frames.png, time-slices).
- **V1 motion is "kick and settle"**: frame-to-next similarity of fine structure repeats every ~7 frames (0.23 s, an eighth note at its ~129 BPM): 2–3 frames near 0.80, then ~4 frames at 0.93–0.97; only 0.24 similarity survives 0.5 s; picture brightness variation 0.22; core variation 0.25, follows loudness r=0.54 at +300 ms; colour balance swings lavender/amber/blue between pulses.
- **V1 cross**: each half-arm varies 0.70–0.97 (std÷mean) and is essentially absent 20–34% of frames; up/down r=0.49, left/right r=0.00.
- Builder's older test clip (tmp/clip_46–50): flat 0.97–0.98 similarity, brightness variation 0.03, arms variation 0.02–0.18, never absent. Its stills: constant full-length thin cross, soft blob centred on the core.
- My brief caused part of this ("basic movement", audio mapping deferred to Phase 4). Sent the builder the user's notes, the table, and revised requirements (queued; it runs when its current turn ends): cross must come from hot light via the streak filter, movement driven by the song's pump/hits now (suggested a precomputed cumulative flow phase to stay stateless), smoke carried along a flow instead of wobbling in place, motion measurements folded into compare.py and reported against the reference.
- PLAN.md: §3 correction added, §10 scorecard rows added, §11 Phase 2 now requires a frame-by-frame study of each reference first.
- Process rule from now on: before any look is built, go through its reference at every frame and measure motion; never characterise motion from sparse stills.

## 2026-12-04 01:46 IST (builder session, Phase 2a: V1 look)
- Done; report `reports/phase_2a.md`, outputs `out/phase2/v1/`. Waiting for reviewer and the user's eye before the next look.
- V1 studied from all 412 frames: flame-render structure (filaments + log-density haze, stipple, cross at exact centre with quadrant seams, montage with crossfades).
- New generator `viz/shaders/flame.vert` (stateless chaos game, 20 steps, 8 variations, per-step gaussian jitter = structure-following softness). Genome `params.Flame`: seeded, affine = rotation x bounded scales x shear, drifting (no collapse into sticks). Colour from `viz/palettes/v1.json` (sampled by `viz/compare.py palette`), transforms take palette positions by their share of steps.
- Resolve: colour = rgb/count, log density, density estimation (kills speckle), vibrancy. Fringe moved after the grade. New hatch arms with per-cell per-frame dither = the user's cross-hatched texture (default 1.2, 128 cells, arm 0.005).
- 15 rounds (over the ~12 guide: round 13 genome change for motion). Final: seed 8; scorecard clip mean 0.137 (0.14), near-black 40% (26%), sat 0.29 (0.28), hues blue 53/violet 44/magenta 3 (43/36/10), motion 0.0084 (0.0128).
- Live tier now 960x540 @ 0.5 pt/px (lens 5.3 ms, frame 9.95 ms median, 0.1% over). 1080p export 110-160 ms/frame.
- Remaining diffs ranked in report §6: colour zoning, seam/partial cross, montage vs single cloud, constant core glint (CG), veil, occasional spherical rings (CG).

## 2026-12-04 01:52 IST (reviewer session) — every-frame study of V2, V3, V4; PLAN.md updated
- User asked for the same frame-by-frame study on the other references and a plan update where needed.
- Tools: refs/motion_study/study.py (general; now import-safe), v2_scenes.py (V2 cuts, settle, music sync). Outputs per clip in refs/motion_study/v{1..4}/. Write-up: refs/motion_study/FINDINGS.md. Every frame measured; sheets read: V3 2.0/4.4 s + overview; V4 4.4/9.6/20.3/22.4 s + time-slice; V2 7.5/13.0/18.2/25.4/28.6/32.2/37.0 s + overview + time-slice.
- **Shared signature: all four change hard ~5 times a second (every 5-7 frames at 30 fps), calm between. None drifts.** Song's pump peaks 3.5-4.3/s per section (eighth = 0.227 s), so the song's own pulse supplies this; no grid needed.
- **V2 is ~20 scenes cut together** (cuts at 1.50 2.17 3.33 5.53 7.30 7.63 8.07 8.60 10.53 12.30 14.57 22.17 24.20 28.87 30.93 33.20 34.70 36.83 39.47 40.23 s; typical 1.8-2.3 s; one 7.6 s hold). After each cut change-to-next decays 0.55 -> 0.13 in 1.2 s (coarse 0.30 -> 0.016: real). No travel (whole-frame slide 0.01 short-sides/s; directions even). Exposure flutter every 5-9 frames, depth 0.4-1.9x local mean, follows fast loudness at 0 lag for first 18 s (r 0.5-0.8), not later. Sharpest when dark/quiet (r sharp~loud = -0.47). Scene types: fixed bars, open bokeh, top-bottom mirrored (24.2-28.9 s). Warm hues ~60% of length.
- **Corrections to my earlier claims:** V2 "200 ms lag" was the 0.2 s pulse period aliasing (0 ms fits equally, r=0.49). V2 has no "rain". V3's "fastest motion" was flashing, not movement. V4 is not calm.
- **V3 = held shape that flashes**: 34 flashes in 6.6 s, every 5-6 frames, up in 1-2 frames, down in 2-3; floor 0.28, peaks 0.40-0.66 growing; similarity 0.97-0.99 between; 0.64/0.41/0.20 of fine structure left after 0.5/1/2 s; none of it sliding.
- **V4 = restless**: re-forms 5/s at irregular 3-10 frame gaps (curtains, fans above/below horizon, tilted streak, bare cross); only cross + horizon persist (0.26). Half-arms: ~2 flares/s, 6-7 frames wide, absent 30-41%; vertical vs horizontal pair r=0.06. Core never below 0.29. Quiet stretch 15.9-18.6 s. Burst at 4.87 s = 1 white frame + 3 afterglow frames.
- **V1 additions:** fine structure left 0.25/0.26/0.23 after 0.5/1/2 s (the lasting quarter is core+cross). Slow brightness trails loudness 300-400 ms (r=0.60); the fast kicks match the music's pulse rate but not its loudness frame by frame (r~0), trigger unknown. Sharpness vs loudness r=-0.03.
- PLAN.md changes (backup of the previous version in the session scratchpad): §1 pulsed-movement bullet; §3 new "How they move" table + corrected sound notes; §6.2/6.4/6.6 touched; new §6.8 pulses, kick-and-settle, flash, arm flares, re-forming shapes, scenes; §7.1 lag wording; §7.2 routing rows; §8 per-section behaviour rewritten (placements unchanged); §9 rule 1 evidence; §10 scorecard filled for all four; §11 phase 2/3/4 wording; §12 flashing risk (refs exceed the 3-flashes-a-second guideline); §13 item 4 reworded, item 6 reworded, new items 8 (V2 scene cuts per bar), 9 (flash rate/depth), 10 (V4 in intro though restless).
- Builder status at this time: Phase 2a report written 01:38 (before my corrective message ran); it is now reworking V1 motion (out/phase2/v1/kick, motion). Not yet reviewed. Next: send it the findings, then review Phase 2a when it reports again.

## 2026-12-04 01:54 IST (reviewer session) — frame-rate check on the references
- User asked whether the references run at about 24 fps for a cinematic feel, and whether to emulate it.
- Measured (refs/motion_study/framerate_check.py, every frame): all four are constant 30 fps files; repeated frames V1 9/411 (all in first 0.3 s), V2 13/1253, V3 18/199 (irregular, in still gaps between flashes), V4 0/959. A 24-fps source would repeat 1 frame in 5 (20%) in a regular pattern. So: not 24 fps. The stepped feel comes from hold-then-jump content (pulses every 5-7 frames), not from frame rate.
- Recommendation given: don't emulate 24 (not what the refs are; uneven on 60 Hz phone screens). The real choice is 30 (what the refs are) vs 60 (what the user asked for). Frame rate is one setting; compare the same V1 clip at 30 and 60 at the V1 gate. PLAN.md §13 item 11 added, default stays 60 until then. FINDINGS.md §6 added.

## 2026-12-04 01:57 IST (reviewer session) — user decision: 30 fps
- User: "Make it 30 FPS in the plan as well. Let the builder keep building as it is doing currently, and then let's see."
- PLAN.md changed to 30 fps throughout: §2 item 7, §5.1 live budget (33 ms per frame), §9 master format, size options now 1080p30 / 4K30 / upscaled, YouTube guidance 8 vs 35-45 Mbps, estimates halved (7,440 frames; 1080p 20-40 min, 4K 1-2 h), §10 note, §11 phase 6, §12 live risk, §13 items 2 and 11.
- Builder NOT messaged about this, per the user. Its viz/timeline.toml still has [output] fps = 60. Already queued for it (sent before this decision): V1 motion rework from the every-frame findings, and a V1 clip exported at both 30 and 60.
- To do at the V1 review: tell the builder to set fps = 30 as the default, re-tune the live tier for the 33 ms budget, and re-measure export time.

## 2026-12-04 02:22 IST (builder session, Phase 2a rework after user feedback + reviewer motion study)
- User: cross constant, nebula "colloidal/wiggling" not smoke, too fast. Reviewer measured V1 frame-by-frame: kick-and-settle (dips every ~6 f), arms off 20-34%, core var 0.25.
- compare.py `motion` added (refs/motion_study method; first-peak period, kick share, hold similarity, arms, core, strips/time-slices).
- Rebuild: params.Drive = onset kick curve (threshold 0.5, decay 0.05 s) integrated into a song phase (drift 0.1/s + kick 8); flare curve (0.06/0.35 s) for brightness/core/tint. flame.vert rewritten: emission from flame at per-point emission phase + curl-noise advection on a fixed phase grid (true advection, stateless), fade with age. Drawn cross removed; arms only from streaks with per-arm gains. Streak weighting fixed (exp falloff, was 1/d). Hatch dither + film layer keyed to phase.
- Final clip 44-54 vs V1: frame-to-next 0.946/0.800 vs 0.932/0.819; kicks 30% vs 38%; holds 0.978 vs 0.960; drift 0.062 vs 0.070 h/s; arms off 37-47% vs 20-34%; picture var 0.13 vs 0.22; core var 0.11 vs 0.25. Stateless + refine bit-exact re-checked. Live 960x540 frame 11.2 ms median.
- Remaining (report §7): colour zoning (lavender), web-like composition vs hot centre, irregular pulse (onsets), weaker light swing, arm correlation from shared core.

## 2026-12-04 02:42 IST (builder session, Phase 2a: pulse list + every-frame study + 30/60 fps)
- Read refs/motion_study/FINDINGS.md and PLAN §3/§6.8/§7.2/§8/§10/§13 (#11: 30 fps decided by user; settings default left at 60 per reviewer).
- params.Pulses (engine primitive, PLAN 6.8): pulse list at load from a feature's peaks (V1: pump, prominence 0.05, gap >= 0.12 s -> 3.9/s in A) or a seeded irregular clock. params.Drive now pulse-driven: kick phase jumps (0.75, decay 0.08 s, drift 0.8/s), flash (0.015/0.06 s), per-pulse colour cast, per-half-arm flares on 30% of pulses (0.27-0.57 s). Core point steady (feeds arms), halo swells with level_slow (0.3/0.5 s smoothing)^4. Smoke life 1.0, soften 0.0025, streak gains 9/7.
- render.py --fps (names carry fps). Clips 44-54 at 30 and 60 fps. Pulse timing: 30 fps 34/39 within a frame, median +10 ms; 60 fps 39/39, +3.3 ms.
- study.py (reviewer's tool) on both: frame-to-next 0.944/0.815 vs V1 0.934/0.819; left after 0.5/1/2 s 0.35/0.21/0.22 vs 0.24/0.25/0.24; arms var 0.75-0.87, absent 23-32% (V1 0.70-0.97, 20-34%); up-down .37 left-right -.04; core 0.75-0.95 var 0.07 (V1 0.41-0.93, 0.25) = main remaining gap; colour lacks amber/magenta.
- Report: reports/phase_2a.md, first section dated 02:40.

## 2026-12-04 02:40 IST (reviewer session) — Phase 2a review (V1 pulse rework): motion PASS, look NOT YET
- Read reports/phase_2a.md (02:40 section). Re-ran my study.py on out/phase2/v1/clip_44.000_54.000_1080p_30fps_9x16.mp4: reproduces the builder's numbers exactly (frame-to-next 0.944/0.815 vs V1 0.934/0.819; left after 0.5/1/2 s 0.35/0.21/0.22 vs 0.25/0.26/0.23; arms variation 0.75-0.87, absent 23-32%; core 0.75-0.95, variation 0.07). Pulse primitive (params.Pulses) is general, stateless, timing verified by the builder at 30 and 60 fps.
- Viewed: v1_stills_9x16_vs_reference.jpg, stills/side_2, 48 consecutive frames of ours (2.0-3.6 s) beside V1's (4.07-5.63 s), metrics.png.
- New tool refs/motion_study/shape_check.py (every frame). V1 vs ours:
  - hue of lit pixels: V1 violet 63 / magenta-pink 22 / blue 11 / warm 3 % (warm up to 14% of a frame at 95th pct, 38% max); ours violet 96 / pink 3 / blue 0 / warm 0.
  - near-white disc at centre: V1 absent in 57% of frames (area 0-0.26); ours present in 100% (constant ball).
  - arm taper (short-sides to fall to half / a fifth): V1 0.07-0.14 / 0.37-0.48, far end 0.08-0.24; ours vertical arms still above a fifth at 0.82-0.88 (full-length even band).
  - light concentration by radius is already close (0.08/0.23/0.53 vs 0.06/0.22/0.50).
- By eye: ours is an even web of soft tubes enclosing rounded cells (the user's "colloidal"), a permanent white ball, wide purple full-length arm bands, one colour. V1 is haze volumes with colour zones, an irregular hot spot that can sit off-centre, thin sharp bluish-white tapering arms, a seam across the horizontal axis.
- Verdict: do not pass to the next look. Sent back for a fix round on: core, arms, colour zoning, smoke structure. Also told it to make 30 fps the default (user decision 01:57). Pulse regularity left following the song (user's call after watching with sound).

## 2026-12-04 03:06 IST (builder session, Phase 2a look fix round: core, arms, colour, smoke; 30 fps default)
- Status vs reviewer's four issues (shape_check + study.py, 44-54 s, 1080p30, 9:16):
  - Core PARTLY: drawn disc gone (no near-white in 53% of frames vs V1 57%; radial profile matches), but dense smoke still forms a round pink-white mass at 0.7-0.85 in stretches (area >0.7 in 95% of frames vs V1 66%); core var 0.16 vs 0.25; lag +33 ms vs +300.
  - Arms PARTLY: thin bluish-white, near-core taper on target (half 0.06-0.13, fifth 0.34-0.43); 9:16 up/down far end 0.05-0.06 vs 0.08-0.10, cross faint by eye; flare timing kept.
  - Colour: shares CLOSED (61/26/7/6 vs 63/22/11/3, warm p95 0.16 vs 0.14) but max warm 0.20 vs 0.38 and dominant-colour changes 1.6/s vs 11/s OPEN; warm reads salmon not amber.
  - Smoke OPEN: haze 70% + seam flow in, still ribbons/tubes; persistence 1/2 s 0.12/0.09 vs 0.25/0.24.
- Mechanisms: core = invisible streak source (streak_down), no resolve core/halo; hot_warmth/hot_level, vibrancy 2; two-part streak falloff (tail, tail_length), arm colour from V1 (palettes/v1.json arm) + streak tint; zone field at current position through logistic CDF; per-pulse tint off; haze_share/min/max, flow_large, seam_flow; soften 0.0015; bloom lower.
- fps = 30 default; live renders once per video frame (frame_for_index, same as export), refine keyed on frame index; live tier 1280x720 @ 0.5 ppp: median 18.7 ms, p95 21.5, 0% over 33.3 ms.
- Bug found and fixed: live was 16% brighter/pinker than final; hot-warmth test read the noisy per-pixel count. Now reads the DE neighbourhood density (resolve.frag); live within 4%, final -3%.
- Stateless re-checked (61.25 s byte-identical; refine == final tier at 720p). Pulses 36/39 within a frame. Export 150 ms/frame at 1080p.
- Rounds r1-r10 (over ~8 budget) + final; stopped. Recommendations in report (smoke: wider emission + finer flow octave; zones re-form per pulse; centre mass; longer h tail).
- Report: reports/phase_2a.md, section dated 03:06.

## 2026-12-04 03:11 IST (reviewer session) — Phase 2a fix round REJECTED; cause found; builder sent back to round 15
- Builder's fix round (report 03:06): numbers moved toward V1 (hue shares 61/26/7/6, no white disc in 53% of frames, arm taper on target) but the picture got worse: flat salmon-pink blobs on purple haze, faint cross, no fine structure. My re-measure reproduces its numbers.
- User, looking at rounds/round_15.jpg next to it: "almost got it right and then fucked it up at the very end ... initially it kind of looked very promising".
- Root causes, mine first: (1) after the user's motion notes I told the builder the smoke should be "carried along a flow". Wrong: V1's change is in place (share explained by sliding -0.06). That led to curl-noise advection, which replaced round 15's filaments with tubes. (2) My last review set numeric targets; the builder met them by blurring 70% of points, hiding the core and tinting dense areas, which lowered quality. I never required the round-15 picture to be kept, and never compared against it. (3) No version control or snapshots, so the round-15 generator was overwritten.
- Recoverable: round-15 flame.vert is in the builder's session log (heredoc 19:37Z + patches to 19:48Z). Its settings/resolve changed via shell patches too; builder to rebuild and prove with re-rendered round-15 stills.
- Sent to builder: snapshot viz/ to snapshots/ before every change of approach and every shown round; restore round 15; motion by moving the flame's own transforms on the pulse list (kick then ease, continuous direction, in place), no advection/haze share/density tint/colour field; colour carried by the transforms across V1's whole palette and rotated on pulses; keep pulses, flash, arm flares, two-part streak, 30 fps, hatch. Review sheets now three columns: V1 | round 15 | this round. Numbers are guard rails, not targets.
- Review rule for me: every round is compared by eye against the best previous round as well as the reference, before any numbers.

## 2026-12-04 03:23 IST (reviewer) CORRECTION: user likes the fix-round haze; my round-15 instruction is withdrawn

- My previous entry misread the user. They did NOT mean round 15. They like the haze of the fix round (zone-contrast survey, round 21). Their complaint is about the fix-round FINAL render: "very blobby and static. even less reactive".
- The user stopped the builder session themselves. Do not restart it without their say. The builder had only made a snapshot (snapshots/20261204_0311_fixround_final); viz/ is still the haze build, untouched since 03:08.
- The instruction "restore round 15 / remove haze" is WRONG and must be withdrawn in the first message when the builder restarts.
- Diagnosis (my own settings-only test renders from the scratchpad, builder files untouched; measured every frame with refs/motion_study/coarse_check.py):
  - Blobby = light.hot_warmth 0.8 paints dense light flat salmon, plus light.vibrancy 2.0. Setting hot_warmth 0 and vibrancy 1.3 removes the flat pink masses and leaves the haze.
  - Static = the flame's transforms only wobble around one fixed pose (flame.evolve_amount 0.3, evolve_speed 0.6, flow_evolve 0.2). Mid-size detail still the same after 0.1/0.2/0.5 s: current 0.84/0.66/0.35, V1 reference 0.76/0.39/0.27.
  - Less reactive = fast brightness swing fell (0.39 before the fix round, 0.32 after), pulse colour cast off (drive.tint 0), bloom lowered, centre never flares white (near-white area max 0.008, V1 up to 0.256).
- Two test variants for the user, in out/review_tests/haze_2026-12-04/ (settings files, 10 s 1080p clips with sound in both orientations, every-0.2-s strips):
  - A_haze_only: hot_warmth 0.0, vibrancy 1.3, evolve_amount 1.0, evolve_speed 0.9, flow_evolve 0.5, exposure 0.1, flash 2.5, bloom gains [0.4, 0.7, 0.9]. Measured 0.68/0.43/0.18, fast swing 0.39.
  - B_haze_with_some_bright_ribbon: same but hot_warmth 0.25, hot_level 4.0, vibrancy 1.5. Measured 0.64/0.40/0.15, fast swing 0.38.
  - Overshoot for reference: evolve_amount 1.0, evolve_speed 1.2, flow_evolve 0.8 gives 0.55/0.22/0.07 (changes faster than V1).
- Still open: a centre flare on pulses without a drawn ball; pulses are 3.3-3.7/s and irregular against V1's regular 4.6/s (user's call); amber is absent in A.
- Lessons: (1) never assume which version the user means; name the file and confirm before directing the builder. (2) Numbers are guard rails; each round is judged by eye against the reference and the best earlier state. (3) My fine-structure metric missed that mid-size shapes were static; coarse_check.py covers that.
- Waiting on the user: which of A or B is closer, and whether to restart the builder.

## 2026-12-04 03:26 IST (reviewer) USER DECISION: variant A (haze only) is the V1 baseline

- Asked "restart the builder from A, from B, or neither?"; the user answered "i like this A, haze only". Read as: adopt A and restart the builder from it.
- A = out/review_tests/haze_2026-12-04/A_haze_only.toml. Against the current viz/timeline.toml it changes, inside looks.v1: light.hot_warmth 0.0, light.vibrancy 1.3, flame.evolve_amount 1.0, flame.evolve_speed 0.9, flame.flow_evolve 0.5, light.exposure 0.1, drive.flash 2.5, lens bloom gains [0.4, 0.7, 0.9].
- B (bright ribbons) not chosen. Do not add ribbons or amber to the baseline.
- Brief to the builder: withdraw the round-15 instruction; adopt A exactly; snapshot; prove the adopted build matches the A clip; then ONE separate option (A plus a centre flare on pulses, no drawn ball) as its own settings file and clip, not folded into the baseline. Pulse timing and colour untouched. Stop and report.

## 2026-12-04 03:47 IST (builder session, V1 restart: baseline A adopted, option C built)
- Reviewer's round-15 restore was withdrawn before I started it (only snapshot 20261204_0311_fixround_final made).
- A adopted: viz/timeline.toml = out/review_tests/haze_2026-12-04/A_haze_only.toml (8 values; comments beside hot_warmth/vibrancy reworded only). Snapshot 20261204_0327_A_baseline.
- Proof: 44-54 s 1080p both orientations: 300/300 decoded frames identical to A's clips (framemd5), audio identical, files differ by 1 container byte. Fix-round clips moved to out/phase2/v1/superseded_0306_fixround/. coarse_check: mid 0.2 s 0.43, fast swing 0.39 (= reviewer's A).
- Option C (separate; gains 0 in baseline): drive.centre_* settings. On 70% of pulses (own seed) the core source feeding the arms rises x(1+centre_gain) and dense matter near the crossing is multiplied by 1 + centre_matter*(density/15)^2 within 0.1 frame heights (resolve.frag); attack 0.015 s, decay 0.1 s. C = gain 3, matter 2 -> out/review_tests/haze_2026-12-04/C_haze_with_centre_flare{.toml,_9x16.mp4,_16x9.mp4}, sheet C_haze_with_centre_flare_vs_A_vs_V1.jpg.
- Baseline unchanged by C code: still byte-identical; full clip 300/300 decoded frames identical to A both orientations; stateless + refine re-checked; live runs. Snapshot 20261204_0347_A_baseline_with_C_option_off.
- By eye: C = A between flares; flares last ~3 frames, follow the matter (hot spot at crossing, irregular fold blowout), white/blue-white not warm, smaller and shorter than V1's. Strongest flare (f293) is a big white burst with broad streak bands (may read as a star).
- Failed tries kept in C_check: try1 round weight -> soft white ball; try2 core only -> thin cross; try3 axis-shaped weight -> fat drawn plus; try4 too strong -> whiteout (A's centre is 3-50x mean density).
- Guard rails C vs A vs V1: mid 0.2 s 0.42/0.43/0.39; fast swing 0.42/0.39/0.29; near-white none 36%/72%/57%, p95 area 0.138/0.002/0.256.
- Report: reports/phase_2a.md section 03:47. Stopped; no V4 or other look.

## 2026-12-04 03:51 IST (reviewer) Review of the builder's 03:47 round: A baseline PASS, option C NOT READY

- Baseline: viz/timeline.toml equals A in every value (comment-stripped diff; only the new centre_* keys are extra, gains 0). I re-rendered 44-54 s with the current code myself: all 300 frames identical to A_haze_only in both orientations (framemd5). Snapshot: snapshots/20261204_0347_A_baseline_with_C_option_off.
- Option C (drive.centre_gain 3.0, centre_matter 2.0), my own every-frame check against A (9:16): 11 visible flares in 10 s (1.1/s), lengths 1-8 frames, median 2; near-white centre share max 0.089 (A 0.0002). Motion guard rails unchanged (0.42 after 0.2 s, fast swing 0.42).
- By eye (out/review_tests/haze_2026-12-04/C_strongest_flares_consecutive_frames.jpg): the two strongest flares (frames 292-296 and 19-20) are a round white ball with a fat four-point star whose bands cross the whole frame. That is the drawn-ball look the core was removed for; the brief said no ball. At frame 19 the ball sits left of the thin cross (about 0.1 frame heights off), so there are two crosses. The flare at frame 166 follows a fold of the smoke (good); the one at 275-278 is a small blob at the crossing (acceptable).
- The builder's line "in none of the frames I looked at does it read as a drawn ball" does not hold for frames 292-296 and 19-20 (it did flag 293 as star-like).
- Against V1: flares are shorter (V1's centre glows for many frames), smaller, and white-blue where V1's are warm.
- Cause (my reading, not tested): the matter term lifts the densest spot within centre_reach, wherever it is, and the streak pass then smears that saturated spot into wide bands.
- Not sent back yet. Waiting on the user: take A as V1 and move on, or fix the centre flare first.

## 2026-12-04 03:53 IST (reviewer) USER DECISION: V1 = C (A plus centre flare), with an on/off switch back to A; proceed to the next look

- User, after seeing the C clips and my "not ready" verdict: "I like C. Proceed. But only if we can make it a toggle to turn it off and quickly switch to A. If that's the case, do that. Else just proceed with C."
- My objection to C's strongest flares (ball and star, double cross) is overruled by the user's eye. Do NOT have the builder change the flare.
- A toggle is possible: C is A plus drive.centre_gain 3.0 and drive.centre_matter 2.0, both 0 in A, and the live window already reloads timeline.toml on save. So: C on by default, one switch turns it off and gives A exactly.
- V1 is approved by the user. Next look per PLAN section 11: V4 (prism cross). Builder to stop and report after V4.

## 2026-12-04 03:59 IST (reviewer) Why the user likes C: every-frame study of the centre flare

- User: "The fact that it was off center and slightly unpredictable is why I liked it. It's exactly the sort of organicity I was talking about, the sort of unexpectedity." I had called exactly those things defects (double cross, ball-size variance). Wrong call on taste; do not repeat it.
- Method: refs/motion_study/c_flare_study.py. C minus A on every frame of the 9:16 clips (same smoke underneath, so the difference is the flare alone), pulse list from the snapshot code. Sheets: out/review_tests/haze_2026-12-04/C_study_every_flare_6_consecutive_frames.jpg and C_study_where_each_flare_landed.png. I read both.
- 39 pulses in 44-54 s; 28 chosen at random to fire (centre_rate 0.7); 21 left a visible flare; 7 left nothing (5 weak pulses, 2 medium ones where no thick smoke was near the crossing). Pulses not chosen add no light.
- Where: 18 of 21 flares are more than 0.02 frame heights off the crossing; median offset 0.042 H (7% of frame width), max 0.114 H (20% of width). Left 10 / right 7, down 10 / up 4. In 17 of 21 the lit spot is in the brightest 4% of A's smoke near the centre on that frame: the flare lights the thickest fold, wherever it is.
- How big: flare light spans 76x smallest to largest; the largest is 13x the median. Pulse strength barely predicts it (r = 0.35): strength-1.24 pulses at frames 27, 191, 246 gave small glints, a 0.86 pulse at frame 166 gave a big one.
- When: only on song pulses. Gaps between visible flares 0.13-1.77 s. Flare light in 28% of frames. Life 1-5 frames, median 2; the lit spot moves up to 0.09 H during its life as the smoke re-forms under it.
- By eye: small pink or white glints on a fold (f51, f112, f239), a streak that follows a curved filament (f166), warm-pink spots with a short horizontal streak (f268, f276), and three big white star bursts with arms across the frame (f19, f293, f299). Colour comes from the smoke under the flare. At f19 the burst is 20% of the width left of the fixed cross, so there are two crosses for two frames.
- Reading (mine): the flare is the smoke itself igniting, not an overlay. The song decides when; the smoke decides where, how big and whether. That is the "organicity". Added as a rule for every look in PLAN section 6.6.

## 2026-12-04 04:26 IST (builder session, Phase 2b: V1 on/off switch + V4 look)
- V1 = C with switch: [looks.v1.drive] centre_flare = true (single source of truth; gains 3.0/2.0 used only when true). Live key C flips it, title shows [centre flare ON/OFF]; saving the toml also switches. Proof 44-54 s 1080p both orientations: on = C clips 300/300, off = A clips 300/300 (out/phase2/v1/switch_proof/proof.txt). On-state clips are the V1 deliverable in out/phase2/v1/; A-state clips moved to superseded_0347_A_baseline/. Snapshot 20261204_0357_V1_approved_C_with_switch. Report phase_2a.md "To watch V1 live" updated.
- V4 built as looks.v4 (generator "prism"): shaders/prism.vert (9:16-native coords -> master; fibre strings = flame chaos game at the shape state's phase, partly shaped into skeletons curtain/fan up/fan down/pyramid/tilted streak/bare, dotted strings, mirror share; dotted horizon + beam as matter, each half following its arm flare; burst rays), params.Prism (state per pulse, 1-2 frame dissolve, creep; bursts on top 0.5% hits >= 6 s apart -> 17.8 s, 25.4 s), chaos.glsl shared with flame.vert (V1 byte-identical), Drive.arm_pair2 (own rng; V1 unchanged), palettes/v4.json.
- Survey (3 sheets): D2 plain skeletons rejected (CG), D1 free flame = central blob, D3 flame in skeletons taken. Rounds r01-r09 (out/phase2/v4/rounds). r08 first round where the cross reads (cross_gain: per-point light, because the density log compressed point-count brightness). Final = r09 values; snapshot 20261204_0420_V4_r09.
- Final 0-20 s 1080p both orientations with sound: out/phase2/v4/final/. Stateless + refine re-checked; live tier 13.9 ms median. V1 on/off re-proof after V4: 300/300 both ways, both orientations.
- vs V4: close on brightness, re-form rate, persistence, arms (absent, pairs), core. Off: matter too uniform/dense/symmetric (mirror 0.89 vs 0.76), colour one mauve (no violet-blue swings, no warm; colour changes 0.1/s vs 16.7/s), burst weak and too even, 3x sharper (dotted), arms don't taper, holds too still.
- Open choices listed in reports/phase_2b.md (re-form source, bursts in intro, warm/green afterglow, skeleton weights, grit). Not started V3.

## 2026-12-04 04:48 IST (reviewer) V4: user prefers r04, rejects r10, stopped the builder; my every-look rule withdrawn; r04 reproducible; bass layer previews

- User, after watching the round clips in out/phase2/v4/rounds: "I think R04 is the best of all of them ... because the cross is not as visibly obvious in it". Torn: "I love how this looks, but ... it wasn't what the reference looks like, but I also still kind of like this." Idea: "Maybe we should also react to the bass though, as like another layer on top of what this already is?" On r10: "I kind of hate [r10] ... worked for the initial one, doesn't work over here. Here it just comes across too chaotic, too noisy." They stopped the builder session. Do not restart it without their say.
- My fault: I wrote the V1 centre-flare finding into PLAN 6.6 as a rule for every look and sent it to the builder; r10 (centre_flare on in v4, shape_change 0.6, jump 1.0) is the result. PLAN 6.6 corrected: the rule is V1 only.
- The live window: I opened it for the user at 04:33 (set [look] active = "v4"), the user interrupted, I closed it and restored active = "v1".
- viz/ now equals snapshots/20261204_0436_V4_r10_matter_events (only dev/v4_final.sh differs). r09 state: snapshots/20261204_0420_V4_r09.
- r04 can be reproduced exactly: r04/settings.toml does not load in later code (new required keys), but with the r09 snapshot code plus wander = 0.0, fibre_gain = 1.0, cross_gain = 1.0 all 600 frames of the 720p 9:16 clip are identical (mean abs difference 0.00). With the current r10 code plus shape_change = 1.0 most frames are identical but some differ (max 6.79 of 255), not investigated. Exact settings: out/review_tests/v4_r04_bass_2026-12-04/r04_exact.toml (run with the r09 snapshot code).
- What r04 is against r09: stronger skeleton mapping (shape_gain 2.0 vs 1.2), zoom 0.4 vs 0.6, shorter strings, no cross_gain (beam and horizon not brightened), horizontal streak gain 15 vs 8, exposure 0.015 vs 0.03, creep 0.1 vs 0.4. Mid-size detail the same after 0.2 s: r04 0.22, r09 0.43, r10 0.50.
- Bass, 0-20 s, every feature sample and every frame (scratchpad bass_study.py, swing.py): the pump IS the bass in the intro (pump vs sub r = 0.89; 89% of sub peaks have a pump pulse within 50 ms). So r04's re-forms are already timed by the bass. But nothing swells with it: brightness vs sub r = +0.11 (best +0.29 at 67 ms), picture size vs sub r = -0.09. Cause for brightness: level_curve = level_slow (attack 0.3 s, release 0.5 s) smooths the notes away.
- Settings-only previews on r04 (r09 snapshot code): light follows a fast sub curve (sub_fast: attack 0.02, release 0.15). Brightness on bass notes / between notes: r04 1.29, mild (floor 0.3, amount 0.7) 1.52, strong (floor 0.1, amount 1.6) 1.77. Subtle in stills. A size swell has no settings hook; needs builder code. Files: out/review_tests/v4_r04_bass_2026-12-04/.
- Waiting on the user: r04 as the V4 look or not; whether and how the bass layer goes in; restart of the builder.

## 2026-12-04 04:51 IST (reviewer) OVERNIGHT MANDATE from the user; plan for the night

- User, going to sleep: "I want you to work on this while I catch some Z's ... I hope there is enough information ... for you to sort of get an idea of what my tastes and likes are. So what I expect from you when I wake up would be the fully rendered video along with rendered patches like how we're doing right now for each of the 4 different types."
- Read as: restart the builder (the user's build process stays: builder builds a phase, reports, I check, I send the next phase). Taste calls are mine for tonight only, each written down as an assumption the user can overrule in the morning. No questions to the user until they are back.
- Order, time-boxed so a full video exists by morning even if a look is rough:
  1. V4 = round r04 exactly, plus a bass layer (light and size swell) behind one switch. r10's random events off.
  2. V3 (silk ribbons) and V2 (bokeh behind bars) patches.
  3. Full-song timeline (PLAN section 8 placements) and a 540p preview of the whole song.
  4. Final 1080p30 render of the whole song in both orientations, plus 1080p patches for all four looks in out/patches/.
- Assumptions made for the user tonight (to list in the morning summary):
  a. V4 look = r04 (they called it the best; they were torn about the reference, I recommended r04, no objection).
  b. Bass layer ON by default in V4 with a switch; strength about my "strong" light preview plus a modest size swell.
  c. Flip = the 16:9 master and a 9:16 view of the same master, as all test clips so far.
  d. 1080p30 for tonight's full render (fastest; 4K is a later choice).
  e. V2 colours: cold end of the reference (violet, magenta, blue, teal) as the main patch, because the brief says "cold, electronic"; one alternative patch with the reference's warm scenes.
  f. V3 flashes as its reference does, on the song's pulses; one calmer alternative patch.
  g. No random off-centre events outside V1 (r10 lesson).
- Taste digest for briefs (user's words): likes haze, grit, dithered texture, cross glow, crisp fibres with real rays (r04), a cross that is not too obvious in V4, V1's off-centre unpredictable flare, reaction to the music with weight on the bass. Dislikes bland, computer-generated, blobby, static (wobbling in place), weakly reactive, too fast, too chaotic or noisy, a cross that never changes. Mix hypersymmetry with organic flow; do not lean on symmetry alone.
- Machine: on AC power, 197 GB free, sleep already prevented; keep-awake requested. Hourly fallback cron set in this session (minute 23) in case a builder report does not wake me; delete it when the night's work is done.
- After a compaction: re-read this entry, then the newest builder entry, and continue from the first unfinished step above.

## 2026-12-04 04:52 IST (reviewer) Overnight: step 1 sent to the builder; step 2 brief prepared

- Step 1 brief (V4 = r04 exactly + bass layer switch + patches in out/patches/v4/) delivered to the builder 04:58; its turn started.
- Step 2 brief written to briefs/overnight_step2_v3_v2.md. After reviewing step 1, send the builder a short message pointing at that file.
- Reference coarse numbers for the V3 and V2 reviews: refs/motion_study/V3_reference_coarse.txt, V2_reference_coarse.txt. Reference clips are in ~/Downloads (AQOCDv* = V3, AQPuWU* = V2, AQOSHh* = V4, AQP8gx* = V1).
- Overnight assumptions a-g added to PLAN.md section 13.
- Fallback cron job 2cc410f7 (hourly at :23) is running in this session.
- 04:53 (reviewer) Step 3 and step 4 briefs also written: briefs/overnight_step3_full_song.md, briefs/overnight_step4_final_render.md. Send each as a short pointer message after reviewing the step before it; amend the file first if the review changes anything.

## 2026-12-04 05:06 IST (builder session, overnight step 1: V4 = r04 + bass layer)
- User picked r04 as best V4 ("cross not as visibly obvious"); asked for bass as an extra layer. Matter-events rule withdrawn for V4 (r10 "too chaotic, too noisy").
- Cause of r04 mismatch on r10 code: r10 burst-from-fibre (burst at 17.8 s) + reordered fibre light multiply. Fix: prism.vert back to the r09 version + vMatter output only. V4 settings = r04_exact.toml + shape_change 1.0. Proof: 0-20 s 720p, 600/600 frames both orientations identical to rounds/r04.
- Bass layer: [looks.v4.bass] bass_layer (switch, key B, title shows state), light 2.5 x sub_fast (0.02/0.15 s), size 0.15 x sub_swell (0.02/0.22 s), fibres only scale about the crossing. Off = r04 exactly (600/600 both orientations). Other looks have bass tables, off.
- Tries r04_bass_try1-3 (rounds/); chosen try3. On/between notes brightness 1.65 (r04 1.22; reviewer mild 1.53, strong 1.98 on my measure); size vs sub r +0.58 (r04 +0.25); mid 0.2 s 0.17 (r04 0.22). Short of 1.7-1.8: lift compressed by density log + roll-off; would need dimming between notes (replacing the loudness follow), not done.
- Patches: out/patches/v4/v4_r04_*.mp4 (bass off), v4_r04_bass_*.mp4 (on), sheet beside. V1 on/off proof 300/300 both ways, both orientations. Snapshot 20261204_0505_V4_r04_with_bass_layer. Renamed out/phase2/v4/final -> r10_events_from_matter_final_not_chosen.

## 2026-12-04 05:09 IST (reviewer) Overnight step 1 reviewed: PASS. Step 2 goes to the builder.

- My own checks, current code: V4 with bass off = round r04 on 600/600 frames in both orientations (720p re-render); V1 default = the C clips on all frames in both orientations.
- Bass layer on (light 2.5, size 0.15), 1080p patches, my measures: brightness on bass notes / between 1.29 -> 1.62; brightness against sub r 0.11 -> 0.32 (best 0.50 at 67 ms); average brightness up 37% (0.110 -> 0.151); lit area of the frame 43% -> 56%; blow-out negligible (near-white area 95th pct 0.03% of the frame, one frame above 3%).
- By eye on out/patches/v4/v4_reference_vs_r04_vs_r04_bass_sheet.jpg: same shapes and re-forms as r04, a little larger and brighter on bass notes; the 11.07 s frame is visibly whiter. Reads as the same picture breathing, not busier. Accepted as is. For the morning: bass on is brighter overall, and light / size are one number each.
- Builder also fixed why r10 code did not reproduce r04 (burst source and multiply order in prism.vert) by returning prism.vert to the r09 version. Snapshot: snapshots/20261204_0505_V4_r04_with_bass_layer.
- Patches so far: out/patches/v4/ (v4_r04_*, v4_r04_bass_*, sheet).
- Next: builder does briefs/overnight_step2_v3_v2.md.

## 2026-12-04 05:24 IST (builder session, overnight step 2a: V3 silk ribbons)
- V3 = flame generator held still (flow 0, drift 0.25/s, no kick), seed 7 (survey), thin sheets, flash 6.0 on every pulse (0.02/0.07 s), density_log 5 so crossings blow out; bass layer light 1.0; new drive settings chord_kick 1.2 / chord_decay 0.08 (new arrangement per chord change) and flash_ramp [167.5, 211.5, 1, 1.5] (zero/neutral for V1, V4; V1 still byte-identical). palettes/v3.json.
- Rounds r01-r03 (out/phase2/v3/rounds); chosen r03. Persistence 0.96/0.86/0.70/0.32 (V3 0.96/0.82/0.59/0.30); fast swing 0.64 (V3 0.56).
- Off: grain softer than V3, sheets near-vertical not two diagonal ribbons, fuller/bluer frame (no dark area), more saturated violet vs cyan-azure.
- Patches out/patches/v3/ (main, calmer = flash 3.0), sheet beside. Report reports/phase_2c.md. Snapshot 20261204_0523_V3_r03.

## 2026-12-04 05:40 IST (builder session, overnight step 2b: V2 bokeh behind bars; step 2 done)
- V2 = new glitter generator (shaders/glitter.vert, params.Scenes): fixed flake count (6000, same at every tier), in focus squiggles / out of focus discs (blur and fill follow brightness_slow = the filter sweep), clusters, twinkle, churn+settle after each cut, dark bars / open / mirrored layouts, one scene per bar from 127.5 s, one colour per scene from a palette-position list. palettes/v2_all.json. Exposure follows the sweep, flash 8 on pulses, bass layer light 1.5, streaks off (they made star glints), strong bloom.
- Rounds r01-r02 (out/phase2/v2/rounds); chosen r02. Mid 0.2 s 0.51 (V2 0.55), fast swing 0.57 (V2 0.71). Off: reads as a clean bokeh field, not V2's photographic macro glitter; bars only read with flakes behind them; flutter shallower; first second bright from the noise-burst tail.
- Patches out/patches/v2/: main (cold colours) and warm (reference sequence), 127.5-167.5, sheet + contact sheets beside. Report reports/phase_2d.md.
- End-of-step proofs: V4 bass off = r04 600/600 both orientations; V1 on = C, off = A 300/300 both orientations (out/patches/v2_patches_log.txt). Snapshot 20261204_0537_V3_r03_V2_r02.

## 2026-12-04 05:38 IST (reviewer) Overnight step 2 reviewed: V3 and V2 exist but are rough. Order changed to protect the full video.

- Read both reports and looked at out/patches/v3/v3_reference_vs_r02_vs_r03_sheet.jpg and out/patches/v2/v2_127.5-167.5_16x9_contact_every_2s.jpg.
- V3 by eye: holds and flashes as designed, but soft blue-violet sheets with no fibre grain, mirror-symmetric frames around 10.7-11.0 s of the patch, darker and far more saturated than V3, vertical sheet instead of two diagonal ribbons, a pink blob at 4.4-4.8 s. Would likely read as "blobby" / computer-made to the user.
- V2 by eye: arc from specks to full works; scene per bar works. But four-point stars on every speck in the sparse scenes (report says streaks are off), an even field of same-sized discs, bars barely read, colours mauve-pink and grey-white instead of blue/violet/magenta.
- Decision: do NOT fix now. Order is now step 3 (timeline + 540p preview) -> step 4 (full 1080p render + patches) -> step 5 (one improvement round each for V3 and V2, then re-render those two sections and join a second full file). A full video exists first; improvements come after. Step 5 brief: briefs/overnight_step5_v3_v2_improve.md. Step 3 brief amended (breakdown must open on specks; do not polish V3/V2 there).
- Not re-verified by me after step 2: V1 and V4 proofs (builder reports both pass). I will re-check after step 3.

## 2026-12-04 06:10 IST (builder session, overnight step 3: whole-song timeline + 540p preview)
- viz/timeline.py (Timeline) + [[timeline]] in timeline.toml, used when [look] active = "timeline" (render.py only; live.py fails fast in that mode). Sections: start, look, set (look-relative overrides), crossover (mix of finished pictures, landing on the section's first pulse; 0 = hard cut), fade. At most 2 engines alive (Engine.release new). Prism burst.extra (placed bursts). V2: brightness_slow release 0.1 + glitter.open [127.5, 128.5] so the breakdown opens on specks (noise burst ends exactly at 127.5).
- Sections: 0 V4 | 44 V1 (0.6 s) | 87.5 V1 lift kick 1.0 flash 3.0 exposure 0.13 (0.6 s) | 124.0 V4 burst at 124.943 (0.15 s) | 127.5 V2 (hard cut) | 167.5 V3 (0.6 s) | 211.5 V4 min_gap 0.3, fade 225-245 (0.6 s). Dropouts black via the silence cut.
- Preview out/full/preview_540p_{16x9,9x16}.mp4 (7440 frames, 37 ms/frame, 4.6 min; 1.2 GB each at the 1080p bitrate), contact sheets every 2 s, section_changes strips. Stateless re-checked (43.9 s crossover, 150 s). V1/V4 proofs pass. Snapshot 20261204_0609_timeline_preview.
- 1080p per frame: V4 94-109, V1 130, V2 60, V3 126 ms -> ~14 min one pass, ~16-20 min both orientations.
- Rough: lift reads like A; late breakdown scenes bright pale grey; V4 sideways in 16:9; burst section starts 0.9 s into the noise burst. Report reports/phase_5.md. 1080p render NOT started.

## 2026-12-04 06:14 IST (reviewer) Overnight step 3 reviewed: PASS. Step 4 (full 1080p render) goes to the builder.

- Preview out/full/preview_540p_{16x9,9x16}.mp4: 7,440 frames, 248.0 s, ALAC audio 248.0 s (my ffprobe and full decode). Black runs only at the song's dropouts (14.07-14.60, 22.70-22.77, 24.50-24.57, 28.07-28.23, 28.57-29.13, 119.53-119.60, 121.13-121.20, 121.33-121.43, 123.17-123.27) and the end (241.67-242.07, 242.67-242.87, 243.40-248.00).
- Timeline as built: V4 0:00 -> V1 0:44 -> V1 lift 1:27.5 -> V4 burst 2:04 -> V2 2:07.5 (hard cut) -> V3 2:47.5 -> V4 outro 3:31.5, fading to black 225-245 s. Crossovers 0.6 s.
- By eye on out/full/preview_contact_every_2s_9x16.jpg: intro and outro (r04 look) and V1 sections read as approved; the lift barely differs from A; breakdown is specks then an even grey/mauve disc field; climax is saturated blue-violet sheets. V2 and V3 rough as known.
- The 16:9 file is the 9:16 picture turned 90 degrees (V4's strings lie sideways in 16:9). Follows "one video I can flip"; flag in the morning summary.
- My own proofs with the current code: V1 default = C on all frames, both orientations; V4 with bass off = r04 on 600/600, both orientations (variant made from the current timeline.toml). Note: out/patches/v4/v4_r04.toml from step 1 no longer loads (missing chord_decay, added in step 2): old patch settings files go stale when required keys are added.
- Builder's estimate for the 1080p render: 16-20 minutes for both orientations.

## 2026-12-04 07:00 IST (builder session, overnight step 4: full 1080p render + patches)
- Full song rendered per section (viz/dev/full_1080p.sh) into out/full/chunks_1080p/ (7 chunks x 2 orientations, kept for step 5), joined by stream-copy of video + song audio muxed once: out/full/TMG_full_1080p30_{16x9,9x16}.mp4, 1.27 GB each. 18.4 min (06:15-06:33), one render at a time.
- Verified (viz/dev/verify_full.py, out/full/verify_1080p.txt): 7440 frames, 248.000 s, ALAC 248.000 s; joined frames == chunks in order (no repeat/gap); audio vs song lag 0 at 10/125/240 s; picture black at 14.067 (dropout 14.07), 123.167; hard cut 127.47/127.50. Black runs only at song dropouts (0:14, 0:22.7, 0:24.5, 0:28, 1:59.5-2:03.3) and the outro fade (black from 4:00.8). Contact sheets every 2 s both orientations.
- Patches: every settings file regenerated from timeline.toml (viz/dev/patch_settings.py); V4 and V3 re-rendered from them = existing clips 600/600 both orientations (patch_verify.sh); V1 new (44-64 flare on/off); V2 re-rendered (opening fix) with step-2 versions kept in v2/superseded_step2_bright_opening/. out/patches/README.txt lists every file and names the code snapshot.
- Final snapshot 20261204_0655_full_1080p_render. Report reports/phase_6.md.

## 2026-12-04 07:02 IST (reviewer) Overnight step 4 reviewed: PASS. THE FULL VIDEO EXISTS. Step 5 (V3/V2 improvement round) goes to the builder.

- out/full/TMG_full_1080p30_9x16.mp4 and TMG_full_1080p30_16x9.mp4: my own ffprobe and full decode of both: HEVC 1080p, 30 fps, 7,440 frames, 248.000 s, ALAC audio 248.000 s, 1.27 GB each. Black runs identical in both and only at the song's dropouts and the final fade (243.40 s to the end).
- Builder's verification (out/full/verify_1080p.txt): joins exact by frame checksum, audio lag 0 samples at 10/125/240 s. Render took 18.4 minutes. Chunks kept in out/full/chunks_1080p/. Snapshot: snapshots/20261204_0655_full_1080p_render.
- Patches: 16 clips in out/patches/{v1,v2,v3,v4}/ with README.txt; settings files regenerated.
- Next: builder does briefs/overnight_step5_v3_v2_improve.md; second full file will be TMG_full_1080p30_*_v2.mp4, the first stays as the fallback.
- If the user wakes before step 5 ends: the first full video and all patches are ready to show as they are.

## 2026-12-04 07:36 IST (builder session, overnight step 5: improvement round V3 + V2, second full file)
- V3 KEPT (closer by eye): new generator `ribbon` (shaders/ribbon.vert; flame.vert untouched): flame drawn as fibres along each sheet's local direction, each fibre holding its emission phase for `life` 0.6 (fixes shimmer: s5_r1 mid 0.2 s 0.36 -> s5_r2 0.89), julia/disc off (no mirror frames), zoom 1.6, vibrancy 1.3, exposure 0.07. Still off: fibre debris clutter, sparse phases ~171.5-172.5 s, ribbons less broad than V3's.
- V2 KEPT (closer by eye): stars came from the lens hatch -> hatch off for V2; heavy-tailed disc sizes (blur_pow 2.5) + 3% soft blooms + wider brightness spread + tighter clusters (empty areas); veil behind bars in bar scenes (bold dark columns); vibrancy 2.5 + distinct blue/violet/magenta positions; flash 16, floor 0 (fast swing 0.65 vs V2 0.71). Still off: colour mostly magenta-pink, blue reads grey-blue.
- Patches re-rendered (v3 main/calmer, v2 main/warm); previous in superseded_step2/. README updated. Breakdown + climax re-rendered into out/full/chunks_1080p_v2/; joined TMG_full_1080p30_{16x9,9x16}_v2.mp4 (other five chunks from chunks_1080p). Verified like step 4: 7440 frames, 248.000 s, ALAC; joined == chunks in order; same black runs; audio lag 0 at 10/150/240 s. First full files untouched (same sizes). V1/V4 proofs pass.
- Snapshot 20261204_0711_step5_V3_ribbon_V2_glitter2. Reports appended: phase_2c.md, phase_2d.md (07:12 sections).

## 2026-12-04 07:40 IST (reviewer) OVERNIGHT RUN FINISHED. Step 5 reviewed: PASS. Waiting for the user's review.

- Second full video: out/full/TMG_full_1080p30_9x16_v2.mp4 and TMG_full_1080p30_16x9_v2.mp4. My own decode of both: 7,440 frames, 248.000 s, ALAC audio 248.000 s, black runs identical to the first files. First full files untouched (06:33 timestamps). v2 differs from the first only in the breakdown (V2) and climax (V3) chunks: out/full/chunks_1080p_v2/.
- V3 step 5 by eye (out/patches/v3/v3_reference_vs_step2_vs_step5_sheet.jpg): new ribbon generator; fibrous, paler azure-white with pink, ribbons crossing in an X, blow-out on flashes, no mirror symmetry. Still off: loose fibre fragments read as debris; around 171.5-172.5 s it thins to a sparse arch over darkness; ribbons less broad than V3's. Could read as noisy to the user; the soft step 2 version is in the first full file and in out/patches/v3/superseded_step2/.
- V2 step 5 by eye (out/patches/v2/v2_reference_vs_step2_vs_step5_sheet.jpg): stars gone, bloom sizes vary, magenta-violet and blue-white scenes, bars read in some scenes. Still not V2's photographed-glitter material.
- Final proofs with the final code, my own renders: V1 default = C on all frames, V4 bass off = r04 on 600/600, both orientations. Final snapshot: snapshots/20261204_0711_step5_V3_ribbon_V2_glitter2.
- Known rough spots for the user: the lift (1:27.5-2:04) reads like section A; V2 and V3 are first passes; the 16:9 file is the 9:16 picture turned 90 degrees; the live window plays single looks only, not the whole timeline; audio in the files is ALAC (lossless).
- Fallback cron 2cc410f7 deleted. Builder session idle. Nothing else running.
- Next, when the user is back: their notes per look (V4 bass on/off and strength, V3 step 2 vs step 5 vs calmer, V2 cold vs warm), then the open decisions in PLAN section 13.

## 2026-12-04 13:40 IST (reviewer) USER REVIEW of the overnight render. V1 and V4 approved as they are; V3 and V2 need fixing; sections to be swapped later.

- User's words: "Overall, kind of good job". "V1 and V4 look wonderful." (V4 in the full video = r04 with the bass layer on.)
- Sections: "I don't like the section choices that you've done for certain sections of the song ... needs to be a little swapping around, but that's fine." No specifics yet; ask which.
- V3, user: "the whole point of it is supposed to be calm and very static, like it's very slow moving with very minimal large movements. That's also how the reference worked. But in this version it's like it has that and it suddenly shifts. That needs fixing."
- V2, user: "the most egregious". Prefers the cold variant. "suffers from the same colloidal sort of issue". The reference is "supposed to look like lattices or raindrops, like you're moving the camera through like diamonds or glass or quartz ... and it's supposed to look organic. So even when you have those sudden bursts of movement, there's still some sort of light or flashing that's happening." Ours "feels very jelly like boing. Look at the first few seconds."

### V3 measured (every frame; script scratchpad v3_shift.py, sheet out/review_tests/v2_v3_feedback_2026-12-04/ours_v3_shift_at_178.3s_12_frames.jpg)
- Ours (step 5 patch, 167.5-187.5): four sudden re-arrangements, at 171.40, 178.33, 182.03, 185.90 s, each over 4-5 frames, big-shape change to the next frame 0.25-0.47. These are the chord changes: [looks.v3.drive] chord_kick = 1.2. The calmer patch has the same four.
- Reference: none. Largest big-shape change to the next frame in 6.7 s is 0.06, and that is a flash (brightness 0.34 -> 0.65), not a move.
- Between the jumps ours also drifts faster: big shapes still the same after 1 s / 2 s: reference 0.98 / 0.94, ours step 5 0.83 / 0.53, ours step 2 0.96 / 0.85. Mid-size detail after 1 s / 2 s: reference 0.59 / 0.30, step 5 0.42 / 0.02 (fibres redrawn every 2.4 s), step 2 0.70 / 0.32.

### V2 studied again at large frame size (sheets in out/review_tests/v2_v3_feedback_2026-12-04/)
- My two earlier descriptions of the V2 reference ("bokeh rain", then "glitter flakes that churn and settle") were wrong about the material. At 480 px per frame it is macro footage of a rigid crystalline material: angular shards, needles and facets, sharp in the focal plane, soft irregular blobs in front and behind. The first scene (0-1.5 s) is a lattice: one wide dark vertical bar and one dark horizontal band make four panes, with fine vertical streaks inside the panes.
- Inside a scene the structure stays put from frame to frame (same shard in the same place at 10.00-10.23 s and 16.00-16.23 s). What changes is light: which facets glint, the overall exposure, a veil of glare from one side, and focus going softer on bright frames.
- Right after a cut (first ~0.6 s) consecutive frames do not match as slid copies (match peak 0.13 against 0.5 settled): different facets are lit in each frame. Camera (script scratchpad v2_cam.py, saved refs/motion_study/v2/camera.npz): most scenes are held (net slide under 0.05 short-sides); four scenes travel 0.13-0.38 short-sides (3.33, 8.60, 24.20, 30.93 s), about 0.05-0.17 short-sides per second.
- Ours (viz/shaders/glitter.vert): every flake is a round dot of the same profile; after each cut every flake is thrown to a new random offset on every frame (churn 0.05 of frame height, dying over 0.5 s) -> dots shake about a rest place and settle: the "jelly boing". Also: all disc radii grow and shrink together with one curve; rectangular patches of fine speckle fog (the veil) blink with the pulses; no lattice (band off), no shards, no facets.
- Conclusion: V2 needs a different model: a rigid field of facets in depth, one camera per scene, light that moves across it. Brief: briefs/step6_v3_still.md and briefs/step7_v2_crystal.md.

## 2026-12-04 13:42 IST (reviewer) Step 6 (V3 still) sent to the builder; step 7 (V2 crystal) written, held until step 6 is checked.

- Briefs: briefs/step6_v3_still.md, briefs/step7_v2_crystal.md. New scripts in refs/motion_study/: shift_check.py (sudden shape shifts, every frame), v2_camera.py (slide and zoom per frame of the V2 reference), frames_sheet.py (time-labelled sheets of consecutive frames).
- No full-song re-render until the user has said which sections to swap. Current order: 0:00 V4 | 0:44 V1 | 1:27.5 V1 lift | 2:04 V4 burst | 2:07.5 V2 | 2:47.5 V3 | 3:31.5 V4 outro.
- Memory added: tmg-v3-taste-notes, tmg-v2-taste-notes; study-references-every-frame extended (read frames at 480 px or wider for material, not only small tiles).
- When the builder reports step 6: run shift_check.py on the whole-section clip myself, look at a sheet, then send step 7.

## 2026-12-04 14:05 IST (builder session, step 6: V3 never re-arranges)
- Brief briefs/step6_v3_still.md. Changed V3 motion only: chord_kick 1.2 -> 0 (the 4 jumps), flame evolve_speed 0.3 -> 0.04 (drift kept at 0.25 so grain/hatch/fibre life unchanged), new flame setting evolve_offset (params.Flame.at adds 2*pi*freq*evolve_speed*offset to GP; 0 for V1/V4) = -11 for V3, picked from out/phase2/v3/step6/survey_offsets.jpg (offset 0 passed through sparse phases 178-195 s; -11 keeps broad crossing ribbons all section).
- shift_check: 0 shifts in whole section (1080p both orientations, max 0.037), main and calmer patches (max 0.037 / 0.019), calmer whole section 720p (0.019). coarse whole section 1080p: big 0.97/0.91 at 1/2 s (patch 0.98/0.94 = ref), mid 0.77/0.46 (ref 0.59/0.30).
- Deliverables: out/patches/v3/v3_{,calmer_}167.5-187.5_*.mp4 (step 5 ones in superseded_step5/), v3_whole_section_167.5-211.5_{9x16,16x9}.mp4, sheets v3_reference_vs_step5_vs_step6_sheet.jpg and v3_reference_every2_vs_step6_every3_frames_187.5-197.5.jpg. README updated. Full song not touched.
- Proofs: V1 switch 300/300 on+off, V4 r04 600/600, both orientations. Snapshot snapshots/20261204_1403_step6_V3_still. Report appended to reports/phase_2c.md.
- Note: old patch settings files for V1/V4/V3 lack evolve_offset and load only with their snapshot code (as README says).

## 2026-12-04 14:05 IST (reviewer) Step 6 reviewed: PASS. V3 no longer re-arranges. Step 7 (V2 crystal) goes to the builder.

- My own shift_check on out/patches/v3/v3_whole_section_167.5-211.5_{9x16,16x9}.mp4 (1,320 frames each): 0 shifts in 44 s, largest big-shape change to the next frame 0.037 (reference 0.06; step 5 had 0.47). Big shapes still the same after 1 s / 2 s: 0.97 / 0.91 (reference 0.98 / 0.94). Mid-size detail 0.77 / 0.46 (reference 0.59 / 0.30; ours holds a little longer). Fast brightness swing 0.59 (reference 0.56).
- By eye (out/review_tests/v2_v3_feedback_2026-12-04/step6_v3_whole_section_every_1.83s_16x9.jpg and step6_v3_178.0s_18_consecutive_frames_16x9.jpg): two ribbons crossing, held from frame to frame through the old shift point at 178.3 s, flashing; over 44 s the crossing turns slowly from a shallow wave into a steeper X and back to a soft arc.
- What changed (diff against snapshot 0711): chord_kick 1.2 -> 0, flame evolve_speed 0.3 -> 0.04, new key evolve_offset = -11 for V3 (0 elsewhere). The builder CHOSE the offset (which part of the shape's evolution the section shows) from a survey sheet, to avoid sparse phases. That is a composition pick made without the user: tell them; survey is out/phase2/v3/step6/survey_offsets.jpg.
- Files: 1080p HEVC with ALAC sound; whole section 44.000 s / 1,320 frames, patches 20.000 s / 600 frames. Step 5 patches in out/patches/v3/superseded_step5/. Snapshot snapshots/20261204_1403_step6_V3_still. Builder reports V1 and V4 proofs pass; not re-run by me this step.
- Full song NOT re-rendered (waiting for the user's section swaps).

## 2026-12-04 14:30 IST (reviewer) USER on step 6 V3: too little motion now. Wants "slightly faster, slightly more fluid, like cloth". Three cloth-wave test variants made by me.

- User's words: "now V3 suffers from the opposite problem where it's too little motion now. The idea is it's like nebula flaps which are moving. Right now it's moving very slowly ... What was happening before is it was moving this slow and it suddenly fell fast. That was a no. Right now it's just moving slow. We need to be slightly faster, slightly more fluid, like cloth."
- Finding 1 (ribbon.vert line 38-43): every fibre is computed at its emission phase and frozen there for its life (2.4 s), fading out and in. Nothing in V3 ever travels; change is a dissolve between still fibres. That is why it cannot read as fluid at any speed.
- Finding 2: raising flame evolve_speed is the wrong lever. At 0.12 and 0.2 (offset recomputed to start on the same shape) the section leaves the broad crossing ribbons and passes through sparse, cluttered shapes (0.12: about 16-24 s into the section; 0.2: about 9-18 s). Evolve speed changes WHAT the shape is, not how it moves.
- Finding 3: computing fibres at the current phase ("carried") gives shimmer: mid-size detail the same after 0.1 s falls from 0.97 to 0.82 even at speed 0.04 (points near the variations' singular spots race about).
- What works: keep step 6 exactly (held shape, evolve 0.04, offset -11) and add a smooth travelling-wave displacement to every point of every fibre (three waves, each displacing sideways to its direction of travel, like a flag). All fibres at a place move together and continuously. New ribbon keys wave_amount (frame heights), wave_length (frame heights), wave_speed (waves per unit phase; x 0.25 = per second).
- Variants (out/review_tests/v3_cloth_2026-12-04/, 167.5-187.5 s, 720p, both orientations, sound, settings beside each, shader ribbon_with_wave.vert): 1 gentle 0.03 / 0.7 / 1.0 (0.25 waves per s); 2 medium 0.05 / 0.7 / 1.4 (0.35 per s); 3 strong 0.07 / 0.6 / 2.0 (0.5 per s).
- Measured on the whole section at 540p: 0 sudden shifts in all three (largest next-frame change 0.034). Mid-size detail the same after 0.5 s: step 6 0.90, gentle 0.84, medium 0.70, strong 0.44 (that is the movement). After 0.1 s: 0.97 / 0.96 / 0.93 (no shimmer). Big shapes after 2 s: 0.89 / 0.88 / 0.89 (composition holds).
- Made in scratch copies of snapshot 20261204_1403 (scratchpad v3exp/), NOT in viz/: the builder is mid step 7 (V2) in viz/. When the user picks, the builder folds the wave into viz/ after step 7.

## 2026-12-04 14:37 IST (builder session, step 7: V2 rebuilt as rigid crystal material)
- Brief briefs/step7_v2_crystal.md. New generator `crystal` (viz/shaders/crystal.vert + crystal.frag, params.Crystal) replaces `glitter` (glitter.vert removed from viz/shaders; kept in snapshots). Settings [looks.v2.crystal], [looks.v2.scenes] (layouts lattice/open; mirror dropped).
- Rigid: pieces laid out once per scene in depth (aggregates at one depth with shared grain + tilted surface); per-flake churn removed; camera = one eased offset per scene (settle 0.01-0.04 fh, tau 0.3 s; 20% travel 0.05-0.17 fh/s), parallax by depth; fill and aperture held per scene from its start. Glints: facet facing vs slow light + last 3 pulses' lights (attack 0.02, decay 0.1) + per-frame burst light after a cut (0.6 s, fading 1.2 s). Shards = triangles/needles in focus, gaussian sprites out of focus (<=64 px; larger blur spreads sprites); fixed sample set 12000 x 80 = Engine.budget (live = final). Lattice (bars + band + thin lines), still streaks, glare from one side on bright pulses; veil removed. flash 4, exposure 1.0, density_log 8.
- Guard rails 1080p: settled next-frame mid similarity median 0.94 (ref 89-95%); mid after 0.2 s 0.61 (ref 0.55); fast swing 0.61 (ref 0.71).
- Deliverables: out/patches/v2/v2_127.5-167.5_{9x16,16x9}.mp4 + toml; step 5 patches (main + warm) in superseded_step5/; sheets (480 px) first 4 s every frame, 12 after cut, 8 settled, ref|step5|step7. README updated. Full song not touched.
- Proofs: V1 300/300 on+off, V4 r04 600/600, V3 = step 6 on 1320/1320 (calmer whole 720p), both orientations. Snapshot snapshots/20261204_1432_step7_V2_crystal. Report appended to reports/phase_2d.md.
- Still off: darker/sparser than ref (diffuse low), round gaussian blobs, whole-shard glints, pale lavender colour, faint streaks, burst spans the whole 1-bar scene.

## 2026-12-04 14:37 IST (reviewer) Step 7 reviewed: V2 rebuilt as a rigid crystal material. The jelly is gone; material still not the reference's. Shown to the user as it is.

- Files: out/patches/v2/v2_127.5-167.5_{9x16,16x9}.mp4 (my probe: HEVC 1080p, 1,200 frames, 40.000 s, ALAC). Step 5 patches (cold and warm) in out/patches/v2/superseded_step5/. Snapshot snapshots/20261204_1432_step7_V2_crystal. New generator crystal (viz/shaders/crystal.vert + crystal.frag); glitter.vert removed from viz/.
- By eye on my own sheets (out/review_tests/v2_v3_feedback_2026-12-04/step7_v2_0.00s_12_frames_large.jpg, step7_v2_20.00s_8_frames_large.jpg, step7_v2_overview_every_1s.jpg):
  - First 12 frames: every piece stays in its place from frame to frame; different pieces light up in different frames. No shaking, no settling. Pieces are thin dashes, wedges and small clusters.
  - Settled lattice scene at 147.5 s: a dark grid in front of soft bloomed clouds, the same from frame to frame, brightness swelling and falling.
  - Still off: glints are round white balls with a hard core; the opening is grey-white, darker and sparser than the reference's violet and magenta opening; the bright scenes are soft cotton-like clouds where the reference is dense crisp sparkle; colour is pale lavender, grey and mauve-pink, not a clear blue/violet/magenta; some dashes are exactly horizontal or vertical and read as drawn; streaks are faint.
- Numbers (guard rails only): mid-size detail the same after 0.2 s 0.61 (reference 0.55); fast swing 0.61 (reference 0.71); builder's settled next-frame similarity 0.94 (reference 0.89-0.95).
- Builder reports V1, V3 (step 6) and V4 proofs pass; not re-run by me this step.
- Not polished further before the user sees it: I have been wrong about V2 twice; their read of the material comes first.
- Pending with the user: V3 cloth pick (1 gentle / 2 medium / 3 strong, out/review_tests/v3_cloth_2026-12-04/), section swaps.

## 2026-12-04 14:43 IST (reviewer) USER on the V3 cloth tests and the V2 rebuild. Both my readings were off.

- V3, user: "I hate all three renditions of your cloth movement ... My ask was simple. Whatever was working with the original V3, just speed it up slightly." The wave was my invention; dropped. Nothing of it goes into viz/.
- V3 now: plain speed ladder, nothing else changed. Step 6 code (no sudden shifts), fibres as they were, starting on the same shape the overnight V3 started on (its phase at 167.5 s was 72.77), flame evolve_speed 0.3 (the overnight speed) / 0.4 / 0.5. Clips: out/review_tests/v3_speed_2026-12-04/ (1 original_speed_no_shifts, 2 one_third_faster, 3 two_thirds_faster). My reading of "the original V3" = the overnight one (TMG_full_*_v2), not step 6; the first clip tests that reading.
- V2 step 7, user: "it's not there yet, but your assessments are still wrong. One, it's not as busy as it used to be. It needs ... more texture. Like the second section in that video looks good. Like it's almost there, but then my main problem is how robotic it looks. It's like, okay, ease out, ease in, ... stop, ease out, ease in, stop ... such a ... repetitive manner. Like it's almost predictable. It comes across very, very machine-like."
- So my "still off" list (round glints, pale colour, cotton clouds, drawn dashes) was not what bothers them. Their two points: (1) busier, more texture; (2) not repetitive.
- Measured cause of (2) (refs/motion_study/v2_template_check.py, new): every scene is exactly 1.818 s; in every scene the slide speed falls the same way from 0.019 to 0.001 short-sides/s over about 1 s and then stands still; brightness within every scene falls the same way from 1.12 to 0.76 of the scene's mean. One template, 22 times. The eased settle came from MY step 7 brief ("may start fast and ease to rest").
- Reference re-read (sheets out/review_tests/v2_v3_feedback_2026-12-04/ref_v2_after_cut_{5.50,12.27,22.13}s_16_frames.jpg; trajectories from refs/motion_study/v2/camera.npz):
  - Scene lengths are irregular: 1.50 0.67 1.17 2.20 1.77 0.33 0.43 0.53 1.93 1.77 2.27 7.60 2.03 4.67 2.07 2.27 1.50 2.13 2.63 0.77 1.53 s.
  - No eased move anywhere. The four "travelling" scenes in the step 7 brief were wrong: each is a jump inside the first 0.2-0.6 s after its cut (scene 24.20: one jump at 2.8 s), then the view is still (0.01 short-sides/s).
  - The burst after a cut is a run of whole different views, a new one on every frame (12.37-12.77 s: 13 frames, 13 views, bright and dark mixed), then it lands and holds. Behind a lattice the grid stays and the content behind it changes each frame (5.60-6.00 s).
- "The second section" I take to be the second scene of the step 7 patch, 1.8-3.6 s (violet, dense small sparkle in clusters). To confirm with the user.
- Next: briefs/step8_v2_busier_not_templated.md to the builder.

## 2026-12-04 14:48 IST (reviewer) V3 plain speed ladder ready for the user; step 8 (V2) sent to the builder.

- First attempt raised only flame evolve_speed (0.3 / 0.4 / 0.5): the clips barely differed (big shapes the same after 1 s: 0.83 / 0.82 / 0.81). Reason: the visible change in V3 is mostly fibres being re-laid every life/drift = 2.4 s, which evolve_speed does not touch. Discarded steps 2 and 3 of that attempt.
- Final ladder raises the look's master speed, [looks.v3.drive] drift (phase per second), so everything that moved in the overnight V3 moves faster together (shape evolution and fibre turnover; flashes stay on the song's pulses). evolve_speed 0.3 as overnight, chord_kick 0, evolve_offset set so each starts on the overnight V3's own starting shape:
  1 original_speed_no_shifts: drift 0.25, offset 30.8947
  2 one_third_faster: drift 0.3333, offset 16.9364
  3 two_thirds_faster: drift 0.4167, offset 2.978
- out/review_tests/v3_speed_2026-12-04/ (167.5-187.5 s, 720p, both orientations, ALAC sound, settings beside each; made with the step 6 snapshot code in the scratchpad, viz/ untouched). My checks: 0 sudden shifts in all three (largest next-frame change 0.044); big shapes the same after 1 s 0.83 / 0.76 / 0.67; mid-size detail after 1 s 0.49 / 0.35 / 0.22. Side effect seen on the fastest: it reaches the thinner, sparser stretches of the shape sooner (about 6-9 s into the clip).
- The cloth-wave variants (out/review_tests/v3_cloth_2026-12-04/) are rejected; kept on disk only as a record.
- Step 8 brief sent 14:4x: briefs/step8_v2_busier_not_templated.md. Builder working.
- Open with the user: V3 speed pick; whether "the second section" of the V2 patch = its second scene (1.8-3.6 s); section swaps.

## 2026-12-04 14:52 IST (reviewer) USER DECISION, V3: "lets just go with the overnight speed on v3" = clip 1 (overnight speed, no sudden shifts).

- V3 settings to fold into viz/: [looks.v3.flame] evolve_speed 0.3, evolve_offset 30.8947; chord_kick 0, drift 0.25 unchanged. Reference clip and settings: out/review_tests/v3_speed_2026-12-04/1_original_speed_no_shifts_{9x16,16x9}.mp4 and .toml.
- My check of that setting over the whole section (540p, 1,320 frames): 0 sudden shifts, largest next-frame change 0.041. Overview: out/review_tests/v3_speed_2026-12-04/1_original_speed_whole_section_every_1.83s.jpg. It thins to sparse fibres around 11-13 s into the section (2:58-3:00), as the overnight version did; the user has seen that kind of stretch and did not object.
- Brief written: briefs/step9_v3_overnight_speed.md. NOT sent yet: the builder is finishing step 8 (V2); sending now would break its V3 proof mid-step. Send when step 8 reports.

## 2026-12-04 15:02 IST (builder session, step 8: V2 busier, no scene template)
- Brief briefs/step8_v2_busier_not_templated.md. Removed eased view (settle/travel/uCam) and the per-scene burst light. New: params.Crystal.schedule (seeded scene kinds bar/half/long/quick, cuts on nearest pulse, min 0.25 s, short kinds followed by bar/long, >= 2 long holds in first 40 s); bursts = runs of different whole rigid views (uView, view gain 0.4-1.6, none at 25% of cuts, 0.1-0.6 s, new view every 1-2 frames; lattice/streaks/glare fixed); per-pulse glint width x0.5-1.6. Busier: grit 0.5 (tiny sharp specks near focus), pieces 24000, fill_min 0.3, blur_amount 0.07.
- 24 scenes in 127.5-167.5: 1.05 1.84 0.72 0.42 0.75 1.97 0.59 0.92 0.32 0.64 1.65 1.80 1.37 2.17 0.26 0.30 0.39 2.06 2.02 7.50 0.89 2.10 7.28 1.56.
- v2_template_check (1080p): slide speed 0 from 0.4 s after every cut (bursts only before); brightness per scene age has no repeated shape (medians 0.88-1.08, wide bands). coarse: fast swing 0.61 (ref 0.71); mid 0.2 s 0.88 (ref 0.55, ours holds more).
- Deliverables: out/patches/v2/v2_127.5-167.5_{9x16,16x9}.mp4 + toml; step 7 patch + sheets in superseded_step7/; sheets v2_three_cuts_16_frames_step8.jpg, v2_settled_8_frames_step7_second_scene_vs_three_step8_scenes.jpg. README updated. Full song not touched.
- Proofs: V1 300/300 on+off, V4 r04 600/600, V3 = step 6 1320/1320, both orientations. Snapshot snapshots/20261204_1459_step8_V2_irregular_busier. Report appended to reports/phase_2d.md.

## 2026-12-04 15:01 IST (reviewer) Step 8 reviewed: V2 has no per-scene template and is much denser. Shown to the user. Step 9 (V3 overnight speed) sent to the builder.

- Files: out/patches/v2/v2_127.5-167.5_{9x16,16x9}.mp4 (my probe: HEVC 1080p, 1,200 frames, ALAC). Step 7 patch in out/patches/v2/superseded_step7/. Snapshot snapshots/20261204_1459_step8_V2_irregular_busier.
- My own v2_template_check with the builder's 24 scene starts: scene lengths 0.26-7.50 s (two long holds, 7.50 and 7.28 s); slide speed 0.000 from 0.4 s after every cut, bursts only before that and different per cut (10th-90th 0.000-2.9); brightness against scene age has no falling shape (medians 0.85-1.06, wide bands). The step 7 template is gone.
- By eye (out/review_tests/v2_v3_feedback_2026-12-04/step8_v2_0.00s_16_frames_large.jpg, step8_v2_overview_every_1s.jpg): the opening is a burst of about seven different dense views in 0.23 s, then one view lands and holds exactly; every scene is a dense field of fine sharp specks and needles in clusters, lattices in some. Observations only, no verdict: the long holds are completely still apart from light (15 of the 40 s); the fine specks could read as powder or a star field; opening scene is grey-white, later scenes violet and mauve.
- Step 9 sent 15:0x (briefs/step9_v3_overnight_speed.md). Builder working.

## 2026-12-04 15:15 IST (builder session, step 9: V3 back to overnight speed)
- Brief briefs/step9_v3_overnight_speed.md; user: "lets just go with the overnight speed on v3". Set [looks.v3.flame] evolve_speed 0.04 -> 0.3, evolve_offset -11 -> 30.8947 (overnight starting shape); chord_kick 0, drift 0.25 unchanged. Diff vs reviewer's 1_original_speed_no_shifts.toml: only these two.
- V3 proof now viz/dev/v3_proof.sh: 167.5-187.5 720p = out/review_tests/v3_speed_2026-12-04/1_original_speed_no_shifts_* on 600/600 both orientations. shift_check 1080p: 0 shifts whole section (max 0.0435), main, calmer (max 0.0218).
- Re-rendered out/patches/v3/ main, calmer, whole section (1080p); step 6 files in superseded_step6/. README updated. Full song not touched. Cloth-wave test not used.
- Proofs: V1 300/300 on+off, V4 r04 600/600, both orientations. Snapshot snapshots/20261204_1512_step9_V3_overnight_speed. Report appended to reports/phase_2c.md.

## 2026-12-04 15:17 IST (reviewer) USER rejected step 8 V2. Older version (step 7) was better; its only problem was the formula. I made the next version myself.

- User's words: "Have you even looked at what your sub-agent ... is doing? Because this is ass. Like the older version was better. The only problem was it was following a very formulaic. Oh, now we change. Oh, now we change ... What this version does is it's just random sparkly bits. Sparkle movement pause. Sparkle movement pause ... And like there's no motion of the camera at all. At least that version seemed to have some sense of camera motion."
- What went wrong, plainly: MY step 8 brief told the builder to remove the camera movement entirely, to add bursts of different views then a hold (a new formula), and to make it denser (it added fine "grit" = the random sparkly bits). The builder did as briefed. I passed it on frames and numbers; I cannot see motion. Step 8 is abandoned: nothing of its bursts or grit is kept. Only its idea of uneven scene lengths is reused.
- New version made by me in a scratch copy of the step 7 snapshot (scratchpad v2exp/; viz/ untouched): out/review_tests/v2_formula_fix_2026-12-04/v2_older_version_uneven_cuts_moving_camera_{16x9,9x16}.mp4 (1080p, 1,200 frames, ALAC), settings .toml, params_with_changes.py and params_changes_against_step7.diff beside it.
- Changes against step 7, nothing else touched (material, pieces, blur, colour, lattice, glints as step 7):
  1. Scene lengths uneven, cut on the song's pulses: about a bar (60%), a half bar (20%), a long hold of 1.8-3.2 bars (20%); 17 scenes in the 40 s: 1.05 5.02 5.77 1.65 1.90 1.37 1.53 2.35 0.91 1.61 1.87 1.07 5.13 1.99 2.09 1.09 3.60. No quick-cut runs.
  2. Camera: every scene has its own move and none comes to rest. Eases out of the cut over its own distance (0-0.06 frame heights) and time constant (0.15-1.2 s) in one direction, into a travel in another direction at its own speed (0.03-0.14 frame heights/s, at most 0.26 per scene) that lasts until the next cut. Step 7 had the same ease for every scene and only 20% of scenes travelling.
  3. Light after a cut: half the cuts have none; the others differ in strength (0.4-1.0), hold (0-0.6 s) and decay (0.3-1.5 s). Step 7: identical at every cut.
  4. fill_min 0.02 -> 0.10: the opening scene shows as many pieces as step 7's second scene (the one the user called good). Step 7's fill per scene was 0.02, 0.10, 0.10, 0.12 ... 0.46, with blur rising from 0.003 to 0.057: the later scenes have more pieces but are softer. Open question for the user: is "more texture" = keep later scenes as sharp as the second one?
- My measurements (v2_template_check with the real starts, 540p test): the view moves through every scene (0.003-0.036 short-sides/s mid-scene, different per scene); nothing stops. Brightness against scene age still tends to fall (1.25 -> 0.72 median, wide bands) in the 540p test, which had burst_none 0.25; final uses 0.5.
- (reviewer, same entry) Step 9 checked: viz/timeline.toml V3 = evolve_speed 0.3, evolve_offset 30.8947, drift 0.25, chord_kick 0. My shift_check on out/patches/v3/v3_whole_section_167.5-211.5_9x16.mp4 (1080p): 0 shifts in 44 s. V3 is settled as the user chose. Snapshot snapshots/20261204_1512_step9_V3_overnight_speed. Builder idle; viz/ V2 is still the rejected step 8 state until the user accepts a V2 version.

## 2026-12-04 15:25 IST (reviewer) USER on my V2 formula-fix version: direction is right; camera needs two changes.

- User's words: "I think I know what you need to do. One, the camera movement is too smooth and too fast at the same time ... slow down the camera just a smidge because it's fast in some scenes, but in other scenes, it's actually kind of perfect ... only requires a very tiny speed change. But then, secondly, it seems to follow a very mechanical [straight] pattern, almost as if it's floating through space, and like the movement is a little too [smooth]. Like almost, it feels like 60 FPS, even though it's not."
- No complaint this time about scene timing, material or density. The version out/review_tests/v2_formula_fix_2026-12-04/ is the base.
- My reading: (1) lower only the fast end of the speed range; (2) the path is a straight line at constant speed, which reads as gliding: make it uneven and not straight; (3) "feels like 60 fps" = too fluid from frame to frame: least certain part, so it gets its own variant (camera moving in steps of a few frames).

## 2026-12-04 15:41 IST (reviewer) V2 camera round for the user's two points: two clips made, ready to show.

- Base: my formula-fix version (out/review_tests/v2_formula_fix_2026-12-04/). Scene cuts, material, light, per-scene direction/ease/speed draws all unchanged (the random draws are in the same order, so each scene starts in the direction it had). Scratch: scratchpad v2exp/ (params_round4_wander.py, v2_r4_{A,B}.toml). viz/ untouched; it still holds the rejected step 8 V2.
- Clips: out/review_tests/v2_camera_2026-12-04/1_slower_wandering_path_{16x9,9x16}.mp4 and 2_slower_wandering_path_in_steps_{16x9,9x16}.mp4 (1080p, 1,200 frames, ALAC), .toml beside each, params_with_changes.py, params_changes_against_step7.diff.
- Change 1, speed ([looks.v2.scene] travel_soften = [0.05, 0.6], settle_soften = [0.08, 0.6], pace = [0.65, 1.15]): travel above 0.05 frame heights/s keeps 60% of the excess; same for the ease's starting speed above 0.08; the pace varies around 0.9 of the scene's speed. Camera's own numbers per scene, previous > new: typical scene 12% slower (median of ratios 0.88; range 0.64-1.16), fastest scene 0.130 > 0.083, fastest peak at a cut 0.314 > 0.230. Two scenes came out slightly faster (x1.05, x1.16) because their pace wave sits high.
- Change 2, path (turn = 1.2 rad, wander_rate = [0.2, 1.2] per s): heading wanders and pace rises and falls in three slow waves per scene. Straightness per scene 0.68-1.00 (median 0.90; was mostly 0.95-1.00); speed inside a scene now varies 1.1-2.2x (was 1.0-1.4x).
- Clip 2 only (step_frames = [1, 3]): the camera takes a new position every 1-3 frames (mean 1.97, so about 15 positions/s); light still changes every frame. This is my guess at "feels like 60 FPS"; least certain part.
- Not usable: whole-frame slide measurement on the rendered clips (new refs/motion_study/v2_path_check.py). It locks onto the fixed lattice and far pieces (84% of frames read as "no move" even on the version the user watched), so only its straightness row means anything (0.98 > 0.89). The numbers above are from the camera itself.
- Round 2 (additive sway, never shown, path still 97% straight) moved to scratchpad v2exp/round2_not_shown/.
- Next knob if still too smooth: hand tremor (small fast shake). Not built; mechanism to be the user's call.

## 2026-12-04 15:51 IST (reviewer) USER DECISION, V2: clip 1 (slower, wandering path, camera moving every frame). All four looks accepted.

- User's words: "Flip one [= clip one]. Now we have our four essentially, but our four different styles of videos don't match up with the sections of the song in terms of style. So our next batch of work is basically ... this section to this section, probably use this ... Would there be any way where I could ... do it via a GUI and maybe also see like a very low resolution preview, sort of like an editor?"
- V2 = out/review_tests/v2_camera_2026-12-04/1_slower_wandering_path_{16x9,9x16}.mp4 (+ .toml, params_with_changes.py, diff against step 7). Clip 2 (stepped camera) not chosen: step_frames mechanism to be removed.
- Brief briefs/step10_v2_accepted_camera.md sent to the builder: viz/ V2 becomes exactly clip 1 (step 8's bursts and grit removed), proof = 1,200/1,200 frames against clip 1, no full-song render.
- Editor question: viz/live.py already plays the song with visuals at 960x540, 0.5 pt/px, ~10 ms/frame, with a seek bar and reload on save, but only one look at a time (it refuses [look] active = "timeline"). My recommendation to the user: extend it (play the timeline, coloured section strip, click + 1-4 to assign, drag boundaries snapping to pulses, save back). Alternative considered: browser page over four pre-rendered proxies (nicer widgets; preview misses per-section settings and crossovers; proxies go stale). Awaiting the user's go-ahead; not briefed yet.

## 2026-12-04 16:08 IST (reviewer) USER: "Yes, build it" (the section editor). Brief written and queued for the builder.

- Brief briefs/step11_section_editor.md. Sent 16:08 as "next after step 10": the builder carries straight on if step 10's proof passes 1,200/1,200, otherwise stops and reports. I review both when it ends its turn.
- Design decisions in the brief (mine, tool design not picture): arrangement moves from timeline.toml's [[timeline]] to its own file the editor rewrites whole; end fade becomes song-level; actions apply to the stretch under the playhead (no selection); 1-4 assign, S split, Backspace merge, drag boundary, X cut<->0.6 s mix, Cmd+Z undo; snap to hits and structure marks, Option = free; every edit written at once, launch backup to out/arrangements/; `set` dropped when a stretch changes look (undo restores).
- Known limits to tell the user: per-stretch tweaks (lift's bigger kicks, noise burst's extra flash) are not editable in the GUI; no zoom on the strip in this version.
- Found in code: live.py refuses [look] active = "timeline"; Timeline.frame mixes on the CPU via read(); Timeline keeps at most 2 engines and builds a Params per stretch. All three must change for a live editor.

## 2026-12-04 16:07 IST (builder session, step 10: accepted V2 into viz/)
- Brief briefs/step10_v2_accepted_camera.md. User rejected step 8; accepted the reviewer's clip 1 (out/review_tests/v2_camera_2026-12-04/1_slower_wandering_path_*). viz/engine.py and shaders/crystal.vert restored from snapshots/20261204_1432_step7_V2_crystal (step 8's view bursts, grit, quick kind, per-pulse glint width removed); viz/params.py = reviewer's params_with_changes.py (checked against their diff) minus step_frames (key and code), docstring updated, i = k alias removed, camera age clamped at 0 before the first scene (live window before 127.5 s; no change in the section). [looks.v2.*] = reviewer's 1_slower_wandering_path.toml minus step_frames; V3 stays step 9.
- Proofs: new viz/dev/v2_proof.sh 127.5-167.5 1080p = clip 1 on 1200/1200 both orientations (patch files byte-identical to the accepted clip); V1 300/300 on+off; V3 v3_proof.sh 600/600; V4 r04 600/600; both orientations.
- out/patches/v2/v2_127.5-167.5_* + toml = proven render; step 8 patch and sheets in superseded_step8/. README updated. Full song not touched. Snapshot snapshots/20261204_1604_step10_V2_accepted_camera. Report appended to reports/phase_2d.md.

## 2026-12-04 16:19 IST (reviewer) Step 10 checked: viz/ V2 is the accepted clip 1. Step 11 (editor) in progress.

- My check: out/patches/v2/v2_127.5-167.5_{16x9,9x16}.mp4 against the accepted clip 1 with cmp: same size, 1 and 2 bytes differ, at offset 95-96 only (container header, not picture or sound). The builder's note says "byte-identical"; strictly it is header-timestamp apart, frames 1,200/1,200 by its framemd5 proof (viz/dev/v2_proof.sh, read by me). No step_frames, uView or grit left in viz/params.py, engine.py, crystal shaders, timeline.toml. [looks.v2.scene] carries travel_soften, settle_soften, turn, pace, wander_rate; fill_min 0.10.
- Snapshot snapshots/20261204_1604_step10_V2_accepted_camera. All four looks in viz/ are now the user's accepted versions.
- Step 11: builder ended a turn at 16:16 waiting on its own background benchmark (viz/editor.py --benchmark running); new files so far viz/editor.py, viz/arrangement.py, viz/song.toml, out/editor/. It resumes when the benchmark exits. Not reviewed yet.

## 2026-12-04 16:32 IST (builder session, step 11: section editor)
- Brief briefs/step11_section_editor.md. One command: `.venv/bin/python viz/editor.py` (keys in its docstring and on the strip). No look or look setting changed; song not re-arranged; full song not rendered.
- Arrangement moved to viz/song.toml (7 stretches as before, comments -> note, fade = [225, 245] now song-level); timeline.toml lost [[timeline]], gained files.arrangement; load_settings refuses [[timeline]]. viz/arrangement.py: load/validate/save (atomic, round-trip checked), pure edit ops, History (undo/redo, save on every change).
- timeline.py: GPU mix (shaders/mix.frag) rounding every op to half like the old float16 numpy mix -> bit-identical; engine pool reconfigured per stretch (configure ~1 ms), Params cached per (look, set); prepare(t) 2 s ahead, warm() at launch. render.py loads the arrangement.
- editor.py: picture + 90 pt strip (blocks by look, loudness, boundaries, mix bands, set dots, fade, section marks, ruler, playhead, key help), edits per brief, snap to onset hits (992) + section marks, Option free, set dropped on look change (message, undo restores), backup to out/arrangements/ at launch, --screenshot, --benchmark [--height]. New setting [live] editor_height = 540 (quality.live 720 unchanged for live.py).
- Proofs: old (step 10 snapshot) vs new timeline frames identical 900/900 (123.5-128.5, 167-168.5, 211-212.5, 224-246 s; out/editor/proof_timeline/proof.txt); editor picture == render.py at 960x540 in a stretch, a mix and the fade; test_arrangement 19/19 on a temp copy; window handler smoke test with save off (song.toml checksum unchanged); V1 300/300, V2 1200/1200, V3 600/600, V4 600/600 both orientations.
- Performance whole song: 960x540 median 15.6 ms, mix zones 3.9% over 33.3 ms; 1280x720 mix zones 100% over (median 41.9 ms). Peak RSS ~305 MB, GPU 189 MB (540) / 283 MB (720). Key to picture 29-47 ms.
- Screenshots out/editor/1_opening_5s.png, 2_mix_zone_V2_to_V3_167.3s.png, 3_after_split_and_assign_V3_at_60s.png. Report reports/phase_7.md. Snapshot snapshots/20261204_1630_step11_section_editor.

## 2026-12-04 16:45 IST (reviewer) Step 11 (section editor) reviewed by code, tests and a hands-on run. Works; three fixes sent back before the user gets it.

- Builder's delivery: viz/editor.py (one command: .venv/bin/python viz/editor.py), viz/arrangement.py, viz/song.toml (arrangement moved out of timeline.toml; fade is song-level), timeline.py mixes on the GPU, [live] editor_height = 540. Snapshot snapshots/20261204_1630_step11_section_editor, report reports/phase_7.md. Builder's numbers: 960x540 play-through 0.0% of frames over 33.3 ms overall, 3.9% inside mix zones (at 720p every mix frame is over, ~42 ms); key press to picture 29-47 ms; 305 MB RSS + 189 MB GPU; old vs new code identical on 900 timeline frames; editor picture = render.py's in a stretch, a mix zone and the fade.
- My checks: read arrangement.py and editor.py in full; ran viz/dev/test_arrangement.py myself (19/19, temp copy); viewed out/editor/ screenshots (strip readable: blocks V1-V4, loudness curve, section names, ruler, mix zones, dots, help line).
- Hands-on (computer use, editor opened on a scratch copy via scratchpad edtest/run_editor_on_copy.py; real viz/song.toml md5 unchanged 425ecb8f...): left/right, up/down, S, 1-4, X, Backspace, Cmd+Z, Shift+Cmd+Z, V all work and save at once. A real click on the strip moves the playhead (2:30.91). Drag: grab and commit work; a full drag could not be proven with synthetic input (background clicks do not move the real cursor that glfw reads; fast synthetic drags deliver too few move events). Option-drag and sound not tested by me.
- Found: (1) TRAP: paused at 0:54.00, S snapped the split to 54.023 s (after the playhead), then 3 changed the stretch BEFORE the split. (2) Notes go stale: assign keeps the old look's note; split copies it to both halves ("A: V1 with the centre flare" ended up on a V3 stretch). (3) Paused at final density the loop redraws at 110-116 fps (title bar): wasted power on this machine. (4) Minor: on mouse release the boundary is committed from the last move event, not the release position.
- A launch backup from my test sits in out/arrangements/ (song_20261204_163256.toml, song_20261204_163454.toml): both are copies of the scratch file at launch = today's arrangement; harmless.
- Not handed to the user yet: the builder's checks read viz/song.toml, so the user should not edit it while the fix round runs.

## 2026-12-04 16:51 IST (builder session, step 11b: editor fixes from review)
- (1) Split while paused moves the playhead onto the new boundary (next 1-4/X/backspace act on the right half); playing: untouched. (2) assign drops note with set (undo restores both); split keeps the note on the left half only. (3) Run loop presents only on change and otherwise waits for events (next video frame when playing; 0.5 s title refresh when paused): measured idle 0 presents/s, 2 wake-ups/s; old loop 97 presents/s on a 60 Hz display with swap_interval(1) (swap not vsync-paced here; cause on macOS not verified). Playing: 30.8 presents/s. (4) Drag commits at the release position (snapped/Option).
- (5) Found and fixed: audio clock ran at 0.59x real time while rendering (old loop too): sounddevice's Python callback starved by the interpreter lock (bare stream 1.000x; with back-to-back rendering 0.189x). New viz/audio.py plays the song in its own process (spawn) and shares (song time heard, monotonic time) per buffer; live.py's Audio replaced by it. After: 1.000x under load; editor playing silent 4.78 s in 4.78 s. Audio process 126 MB (83 MB song moved out of the main process). Not checked by ear.
- test_arrangement 24/24 (notes, split-then-assign and drag release through the handlers); editor_vs_render identical x3; song.toml never opened with saving on (checksum unchanged); live.py benchmark runs. Screenshot 3 re-made. Report appended to reports/phase_7.md. Snapshot snapshots/20261204_1648_step11b_editor_fixes.

## 2026-12-04 17:00 IST (reviewer) Step 11b reviewed and re-tested by hand. Editor handed to the user.

- Builder's fix round (snapshot snapshots/20261204_1648_step11b_editor_fixes): split-then-number, notes, idle redraw, drag commit at release; plus its own find: the song clock ran at 0.59x while rendering (sounddevice's Python callback starved by the interpreter lock, in live.py too), fixed by playing sound in its own process (new viz/audio.py, shared clock).
- My checks: test_arrangement.py 24/24 (my run). audio.py read in full. Clock, my own script on a silent stand-in for the song with the main process kept busy: 8.006 s of song in 8.005 s = 1.0000x, per-buffer drift +0.0 to +0.1 ms, paused clock holds.
- Hands-on in the real window (scratch copy, silent audio, real viz/song.toml md5 unchanged 425ecb8f...): paused at 0:54.00, S then 3 -> split at 54.023 and the part AFTER the split is V3, playhead on the boundary, left half keeps its note, right half has none. Idle title shows 0 fps. Space: plays at 28-30 fps and the title time advances at real time (54.6 -> 56.63 in about 2 s).
- Drag with a real cursor: pressing exactly on a boundary grabs it (no seek) and the release commits to the file. NOT shown end to end: the boundary following the cursor and landing at the release point. Reason is my tooling, not a known defect: the test tool's press does not move the cursor first, its moves while the button is down are not delivered to the window as drags, and its one-shot drag teleports so the press is read at the destination. Covered only by the builder's handler-level tests (2 of the 24).
- Observed: the grab zone is +-5 pt around a 1 px line and the cursor does not change over it; a press 5 pt off seeks instead. Possible later nicety: resize cursor when hovering a boundary. Not requested.
- Not checked by anyone: the actual sound (nobody has listened), Option-drag in the real window.
- Open: user arranges looks in the editor; then full-song render from viz/song.toml (viz/dev/full_song.sh). Do not render before the user says the arrangement is done.

## 2026-12-04 17:12 IST (reviewer) USER's whiteboard plan for the arrangement (photo: refs/whiteboard_arrangement_2026-12-04.jpg). Recorded, nothing changed yet.

- User's words: "While you were fixing and building that, I was manually going through with my whiteboard and making some notes. Look at it, understand, and assimilate."
- Their look names: V1 "Cross + Flare", V2 "Quartz Sparkles", V3 "Nebula weave", V4 "Random Shards".
- Plan (time -> look; their name for the part): 0:00-0:14 V4 | 0:15-0:28 "V4 itself but something diff" | 0:29-0:43 "V4 itself but something more" (all three: "It's a build") | 0:44-1:11 V1 ("Calm vocals") | 1:12-1:27 V3 ("Bridge") | 1:28-1:55 "A mix of V1 & V3" ("Chorus") | 1:56-2:03 V4 ("Intro like build") | 2:04-2:17 V2 ("Complete vibe switch") | 2:18-2:46 V3 ("Vocals come in"; "Slow build" runs from here to 3:30) | 2:47-3:02 "V2 + V3 (?)" | 3:03-3:30 "V2 + V3 + a lil V1 or V4" | 3:31-4:08 "V4 (or V4 + V1)" ("Outro fade out").
- Against today's viz/song.toml (V4 0-44, V1 44-124, V4 124-127.5, V2 127.5-167.5, V3 167.5-211.5, V4 211.5-end): only the first 44 s and the outro keep their look. V2 moves to a 14 s slot (2:04-2:17), V3 takes the bridge and 2:18-2:46, V1 only 0:44-1:11 on its own.
- Their times are whole seconds; each sits within 0.4 s of a detected hit: 15.03, 29.14, 44.02, 71.89, 87.89, 115.99, 123.79, 138.33, 167.43, 183.26, 211.06 s (about 8 bars apart).
- What the build cannot do yet: (a) two or three looks at once in one stretch (4 of the 12 rows: "mix", "+", "a lil"); the engine only mixes two looks during a hand-over, and the editor assigns one look per stretch. (b) "V4 but something diff / more": possible as per-stretch settings of V4, but what changes is not defined; not editable in the editor.
- Undecided on the board itself (theirs to decide): "V2 + V3 (?)", "V1 or V4", "V4 (or V4 + V1)", what "diff" and "more" are, and what "mix" means (layered at once or alternating; proportions).
- Saved to memory: tmg-arrangement-plan.

## 2026-12-04 17:16 IST (reviewer) User's first editor session (17:00-17:1x) changed one boundary; cause is an editor defect. Fix sent (step 11c).

- The user ran .venv/bin/python viz/editor.py themselves. Backup at launch: out/arrangements/song_20261204_170056.toml. Only difference afterwards in viz/song.toml: V2 -> V3 boundary start 167.5 -> 167.42666666666668. Editor closed.
- Same value I got in my test from a press and release on that boundary with no real move: since 11b the release commits snap(release position), so a click in place on a boundary that is not on a snap point jumps it to the nearest hit. Whether the user meant to move it is unknown; I have not put it back (their file).
- Step 11c sent to the builder 17:16: a press and release in place on a boundary changes nothing; test added through the handlers; do not touch the real song.toml.
- My open question to the user (what "mix" / "+" means on the whiteboard) was not answered; do not ask again unless they bring it up.

## 2026-12-04 17:12 IST (builder session, step 11c: click on a boundary must not move it)
- Cause: since 11b a release committed snap(release position) even without movement, so a click near a boundary not on a snap point jumped it to the nearest hit (the user's V2->V3 boundary 167.5 -> 167.4267). Fix in editor.py: a press on a boundary becomes a drag only after 3 points of travel (DRAG); a release before that makes no edit, no undo entry, no write. Real drags unchanged.
- test_arrangement 25/25 (new: click 2 pt off the 44.0 s boundary with 1.5 pt jitter -> unchanged, no undo, file identical). viz/song.toml not opened or written (the user's file; their 167.4267 boundary left as is). Snapshot snapshots/20261204_1712_step11c_click_no_move (song.toml excluded). Report appended to reports/phase_7.md.
- Correction to the entry above: the snapshot is snapshots/20261204_1703_step11c_click_no_move (not _1712_).

## 2026-12-04 17:21 IST (reviewer) Step 11c checked: a click on a boundary no longer moves it.

- viz/editor.py on_mouse/on_move read: a press on a boundary becomes a drag only after the cursor has travelled 3 pt (DRAG); a press and release in place applies nothing. test_arrangement.py 25/25 on my run (temp copy). Snapshot snapshots/20261204_1703_step11c_click_no_move.
- viz/song.toml is as the user left it (only difference from their launch backup: V2 -> V3 boundary at 167.4267 s). Not restored; theirs.

## 2026-12-04 17:32 IST (reviewer) User's message after their first look at the editor; V3 preview diagnosis; step 11d sent; stems analysed.

- User's words: "looking at live preview rn: the V3 one looks scuffed: theres no motion at all and its very cluttered; look at the original reference". On the whiteboard's open rows ("(?)" on V2 + V3, "V1 or V4" at 3:03, "V4 or V4 + V1" outro): "Not sure if it would work; need to experiment to see". "`diff` is shorthand for different more also means the same; like having very similar viz for 43 seconds would be... boring". And: eleven stems exported from GarageBand, "Properly analyse and go through each".
- V3 in the preview, two causes. (1) Preview density: at 0.5 points per pixel V3's fibres break into dashes and specks; at 2 points per pixel, same 960x540, they join into sheets (24 -> 30 ms/frame incl. encode). Evidence: out/review_tests/v3_preview_2026-12-04/. Step 11d sent to the builder: editor draws at [quality.final] points per pixel, largest editor_height that holds 33.3 ms, pause-to-refine removed, re-benchmark, snapshot; no V3 look step. Builder still working at 17:30.
- (2) The V3 look itself is far from the reference even at final quality: reference = smooth translucent veils, large clean dark areas, only the light changing; ours = frame covered in short dashes/specks, frozen then dissolving. Speckle (fine detail / brightness): reference 0.009, ours final 0.032, ours preview 0.039. My earlier V3 reviews judged motion numbers and missed this. A V3 look step against the reference is NOT yet briefed.
- Stems: copies in stems/audio/ (689 MB, 11 files, 24-bit 44.1 kHz, 248.0 s). Findings in TMG_stems_analysis.md, chart stems/stems_by_bar.png, data stems/features.npz + stems/drum_hits.npz, scripts stems/{analyze_stems,summarise,deeper,chart_stems}.py (deeper.py needs a scratch dir for mono 22 kHz copies).
- Tempo 132.00 BPM exactly; bar 1.818 s; bar 1 at 0.15 s. The whiteboard parts sit on bar lines: bars 1, 9, 17, 25, 41, 49, 65, 69, 77, 93, 101, 117 = 0.15, 14.70, 29.24, 43.79, 72.88, 87.42, 116.52, 123.79, 138.33, 167.42, 181.97, 211.06 s. These replace the "nearest hit" times I used before (six were 0.3-1.3 s off: 15.03, 44.02, 71.89, 87.89, 115.99, 183.26).
- Per stem: drums = low thumps (enter bar 8, 3-4 a bar from 2:47), mid hits (from bar 1), bright ticks (bars 17-66); bar 16 silent; no drums bars 69-92 (2:04-2:47). Percussion = chorus only. Bass = short pulses to bar 68, then one held note per 2 bars F-Eb-Db-Bb, ends bar 114 (3:27). Synth = fades in bars 17-23, full from 25, out 66-68, back dark at 2:04 opening to ~1 kHz by 3:00. SFX = 4 events (0:29.4, 1:25.5-1:28.8, 1:55.9-1:58.4, 2:57.1). vocal1 = lead (0:43.8-1:12.5, 1:26.8-1:55.8, 2:24.9-3:37.4); vocal3 = its double chopped into eighths (calm vocals only); vocal2+4 = bridge pair; vocal5 = second voice 2:24.8-3:17. Voices enter at bar 81 (2:25), 4 bars after the whiteboard's "Vocals come in" (bar 77, where the synth gets more active). After 3:45 only the instrumental still sounds (low F1 pulse to 4:04).
- Stems do not add up exactly to the instrumental/master. USER: all stems come from the second project; "the slight amount of mismatch could come from any number of things" (export settings, GarageBand's own variations); "Stop overthinking it." Closed; do not revisit. Stem files are each at their own level (not comparable between files).
- Open: review 11d when the builder reports; brief a V3 look step against the reference; layering of looks in a stretch so the user can "experiment to see"; a V4 build with three stages that look different (the song itself adds one layer per stage: bar 8/9 low thump; bar 17 ticks + synth + vocal chops).

## 2026-12-04 17:50 IST (reviewer) V4 opening-build variants: user said "Yes, make variants". Rendering.

- Asked: "For the opening build, do you want me to make a few V4 variants for the three stages for you to choose from?" User: "Yes, make variants".
- Made by me in a scratch copy of snapshot 20261204_1703_step11c (scratchpad/v4build: make.py writes the arrangements, run.sh renders). Nothing in viz/ touched; the user's viz/song.toml only read.
- Each variant = the user's arrangement with the first V4 stretch split on the bar lines 14.70 s and 29.24 s (hard cuts). Stages 1 and 2 carry `set` values; stage 3 is V4 exactly as accepted (r04 + bass layer) in every variant.
  - 0_V4_as_it_is_now: no changes (comparison).
  - 1_different_shard_shapes_each_stage: stage 1 prism.shapes curtain 1.0, streak 0.5, bare 0.17, others 0; stage 2 fan_up 1.0, fan_down 1.0, bare 0.22, others 0.
  - 2_shards_spread_out_each_stage: prism.light_radius 0.22 -> 0.38 -> 0.6 (as set).
  - 3_shapes_change_faster_each_stage: pulse.min_gap 0.9 -> 0.45 -> 0.1 (as set).
  - 4_dots_grow_into_strings: prism.string_length 0.03 -> 0.07 -> 0.15 (as set).
  - 5_dim_then_brighter_then_flashing: stage 1 light.exposure 0.007, drive.flash 0; stage 2 0.011, 0.7; stage 3 0.015, 1.5 (as set).
- Output: out/review_tests/v4_build_2026-12-04/<name>_{16x9,9x16}.mp4, 0-44 s, 1080p final tier. The render script waits until the builder's renders are done (one render at a time).
- Stretch `set` takes dotted paths into a table (e.g. "prism.shapes.curtain"), so a chosen variant can go into song.toml as it is and the editor can save it.
- Still open after this: review builder's step 11d; layered-look test clips for the four "mix" rows (blend existing looks' renders) once the GPU is free.

## 2026-12-04 17:41 IST (builder session, step 11d: editor previews at final density)
- Editor draws at [quality.final] points_per_pixel (2.0) every frame; pause-to-refine, "refining" state, --refine and Timeline.refine removed (live.py unchanged). [live] editor_height 540 -> 450 (800x450): at 540 final density single-look 36.8% over 33.3 ms; 432 barely better than 450 (0.9% vs 1.3%).
- Found and fixed: V2's crystal fixed sample set (960k) was truncated when a tier asked fewer points (editor 450p asked 720k; live.py too); Engine.add_points now always draws the crystal whole. Final renders unchanged (V2 proof 1200/1200).
- Benchmark 450p final density (2nd run): single look median 22.2, p95 33.0, 4.7% over (V1 165, V2 114, V3 7, V4 63 frames); hand-overs 17-18 of 18 frames over (median 35-48 ms, ~21-28 fps for 0.6 s); runs vary (1st run V1 36, V4 0 over). RSS 289 MB, GPU 139 MB. Key to picture 23-37 ms.
- editor_vs_render identical x3 at 800x450 final tier; test_arrangement 25/25; screenshots re-made; proofs V1 300/300, V2 1200/1200, V3 600/600, V4 600/600. song.toml not opened/written. Snapshot snapshots/20261204_1741_step11d_editor_final_density. Report appended to reports/phase_7.md.

## 2026-12-04 17:44 IST (reviewer) Step 11d checked: passes. (Correction: my entry above headed "17:50" was written at about 17:40; I had not read the clock.)

- Read the diff 11c -> 11d: editor.py draws at [quality.final] points_per_pixel, refine code removed (editor.py, timeline.py); engine.py: a crystal look always draws its whole sample set; timeline.toml [live] editor_height 450. viz/ equals snapshots/20261204_1741_step11d_editor_final_density.
- My runs: test_arrangement 25/25 (temp copy); editor_vs_render identical x3 at 800x450; viz/song.toml differs from the user's launch backup only by their own boundary (167.4267).
- Builder's numbers (out/editor/benchmark_final_450.txt): single look median 22 ms, 4.7% of frames over 33.3 ms; hand-overs 21-28 fps for their 0.6 s. Not re-measured by me (my V4 renders were on the GPU).
- My screenshot of V3 in the editor at 3:10 after the fix: out/review_tests/v3_preview_2026-12-04/editor_after_fix_V3_at_3m10.png. The woven body shows in the centre, but the frame is still covered in separate short dashes; the 800x450 picture is scaled up 2.4x, so it is soft. Reference above our final render: out/review_tests/v3_preview_2026-12-04/reference_above_our_V3_final_quality.jpg. Whether this is still "scuffed" is the user's call; no V3 look step started.
- V4 build variants: render queue started 17:41:34 (scratch copy of 11c; unaffected by 11d).

## 2026-12-04 18:00 IST (reviewer) V4 build: user prefers clip 4. Layered test clips started.

- All six V4 build clips are in out/review_tests/v4_build_2026-12-04/ (checked: stage 3 frames equal the unchanged clip in every variant; stages 1-2 differ).
- USER: "I like 4 the best out of these that I've seen; The rest are too similar." (4 = dots grow into strings, prism.string_length 0.03 -> 0.07 -> 0.15.) Clip 5 finished after they wrote that. Not written into viz/song.toml (their file; asked first). Saved to memory tmg-v4-taste-notes.
- Layered tests for the whiteboard's "mix" rows (user: "need to experiment to see"): single looks rendered at 720p final density from the scratch copy (scratchpad/layers: make.py, run.sh), then blended with ffmpeg. Ranges on the bar lines: chorus 87.42-116.52 (V1 with the user's chorus set + V3); 167.42-181.97 (V2 + V3); 181.97-211.06 (V2 + V3 + a little V1 / a little V4); outro 211.06-248 (V4 with the user's outro set + V1). My assumption: "mix" and "+" = layered at once.

## 2026-12-04 18:13 IST (reviewer) Layered test clips made for the whiteboard's "mix" rows.

- out/review_tests/layer_tests_2026-12-04/ (720p, final density, song audio): 1_chorus_1m27-1m57_V1_and_V3 | 2_slow_build_2m47-3m31_V2_and_V3_then_a_little_V1_from_3m02 | 3_..._then_a_little_V4_from_3m02 | 4_outro_3m31-4m08_V4_and_V1 | 2x_same_as_2_but_every_layer_at_full_strength.
- Method: each look rendered alone over the range (scratch copy of snapshot 11c; V1 in the chorus and V4 in the outro with the user's own per-stretch settings), then laid over each other with ffmpeg's screen blend (scratchpad/layers: make.py, run.sh, blend.sh, blend2.sh). Not an engine feature: the engine still only mixes two looks during a hand-over.
- Strengths: clips 1 and 4 = both looks at full strength. Clips 2 and 3 = V2 and V3 at 60% each, third look at 40% faded in over 0.6 s at 3:02 (bar 101). At full strength V2 + V3 washed out to grey (frame mean 165-196 of 255; kept as 2x); with a third look at 30% the V1 and V4 versions were indistinguishable.
- My read (the verdict is the user's): chorus V1 + V3 and outro V4 + V1 hold together; V2 + V3 is a low-contrast haze at either strength.
- If the user wants any of these: layering has to be built into the engine and the editor (a stretch carrying more than one look with a strength each); not briefed yet.
- Still pending with the user: whether to write V4 build clip 4's stages into viz/song.toml.

## 2026-12-04 18:28 IST (reviewer) USER's verdict on the layered tests; round 2 made.

- USER: "Man, these layerings kind of suck. Only the outro kind of looks good. The chorus, a mix of V1 and V3, might look good in motion with the rest of everything. But then the problem right now is that they just look like two images that are layered on top of each other with not a lot of interaction between them, you know? And I think like the V3 is overpowering in this case." On clips 2 and 3: "i want v2 to be more prominent here its being overpowerd". "I said built up for a reason, not replaced or overpowered".
- Measured (scratchpad/layers/dominance.py, correlation of the composite with each single look): old slow-build clip resembled V2 0.62 / V3 0.85; old chorus V1 0.72 / V3 0.90. So V3 did dominate both.
- Round 2 (blend3.sh 0.35 0.25): base look at full strength, V3 at 35%, third look at 25% from 3:02. Clips 5 (chorus, V1 prominent), 6 and 7 (slow build, V2 prominent, + a little V1 / V4) in out/review_tests/layer_tests_2026-12-04/. Now: slow build resembles V2 0.94 / V3 0.48; chorus V1 0.94 / V3 0.67.
- Not solved by any composite: "two images layered with not a lot of interaction". That needs the engine to draw the looks into one picture (shared light, flashes, glow, grain) instead of stacking finished pictures; not briefed.
- The question about writing V4 build clip 4 into song.toml was passed over; do not ask again.

## 2026-12-04 18:31 IST (reviewer) Step 12 briefed and sent: layered looks drawn as one picture.

- Round-2 composites (clips 5-7, base look prominent) shown. I told the user that stacking finished pictures cannot give interaction and what a real version would be; asked whether the builder should make it, starting with outro V4 + V1 and chorus V1 + V3. USER: "Yes, build it".
- Brief: briefs/step12_layered_looks.md. A stretch = base look at full strength + up to two layers with a strength each (`layers = { v1 = 0.35 }`); each look's light resolved on its own, summed, ONE lens pass with the base look's lens settings; the base look's flash on the whole sum; no-layer stretches bit-identical; editor keys Shift+1..4 and [ ]; speed/memory measured; clips into out/review_tests/layering_engine_2026-12-04/.
- Sent to the builder (session local_d9b8f41d...). Review when it reports: read the diff, rerun the tests, watch the clips' frames before telling the user.
- Not asked again: writing V4 build clip 4 into song.toml (passed over).

## 2026-12-04 19:04 IST (builder session, step 12: layered looks in a stretch)
- Brief briefs/step12_layered_looks.md. Arrangement: stretch `layers = {look: strength}` (<= 2, other looks, 0 < s <= 1), toggle_layer (35%, third refused), layer_strength (5% steps, 5-100%), label; assign keeps layers except one equal to the new base; split copies layers. Engine: finish = resolve + lens; add_light (shaders/add.frag) adds a layer's resolved light x strength into the base's scene before its lens. Params: exposure kept as steady x flash x bass (same order, bit-identical); a layer takes the base's flash. Timeline: base resolve, layers resolve + add, base lens once; pool grows only while all engines are busy, trims after. Editor: shift+1-4 layer, [ ] strength, strip bands + label "V1 + V3 35%", title label; screenshots draw the title line.
- Checks: plain stretches = step 11d code on 900/900 frames (four windows, frozen copy of the user's song.toml); V1 300/300, V2 1200/1200, V3 600/600, V4 600/600; layered editor == render.py (inside V1+V3 35%, and hand-over into plain V4); V3 at 0.0001 vs none max diff 0.0025 (< one 8-bit step); test_arrangement 40/40; screenshots out/editor/4_*, 5_*.
- Speed at 800x450 final density: one look 22.2 ms; +1 layer 38.3 ms (26 fps); +2 layers 48.7 ms (20 fps); hand-over between two layered stretches 82 ms (5 engines, 230 MB GPU). RSS 307 MB. Not lowered; options in report.
- Clips in out/review_tests/layering_engine_2026-12-04/: 1 outro V4+V1 100%, 2 outro V4+V1 50%, 3 chorus V1+V3 35%, 4 slow build V2(base, changed from V3 in that copy)+V3 35%, then +V1 25% from 181.97 s; 1080p, both orientations. song.toml only read. Snapshot snapshots/20261204_1904_step12_layered_looks. Report appended to reports/phase_7.md.

## 2026-12-04 19:07 IST (reviewer) Step 12 checked: passes. Layered looks are in viz/.

- Read the diff 11d -> 12: Engine.finish = resolve() + lens(); add_light() adds a layer's resolved light x strength into the base's scene (shaders/add.frag) before the base's lens; Params keeps exposure = steady x flash x bass and exposes the three parts; a layer's exposure = its steady x the BASE's flash x its own bass; Timeline.looks_of / engine pool grows while all engines are busy and trims after; arrangement.py layers (validate, toggle_layer, layer_strength); editor keys shift+1-4, [ ].
- My runs: test_arrangement 40/40 (temp copy); editor_vs_render identical x3; 7 timeline stills at 360p (30, 100, 126.9, 150, 167.4, 190, 240 s) from viz/ vs older code: 5 identical to the 11c copy, the 2 with V2 in them identical to the 11d copy (the difference to 11c is 11d's crystal fix at small sizes, not step 12). viz/ equals snapshots/20261204_1904_step12_layered_looks. viz/song.toml: only the user's own boundary differs from their launch backup.
- Builder's speed numbers (layer_bench.txt, 800x450 final density): one look 22 ms; base + 1 layer 38 ms (26 fps); base + 2 layers 49 ms (20 fps); hand-over between two layered stretches 82 ms (12 fps, 0.6 s); GPU 230 MB at worst, RSS 307 MB. Not re-measured by me.
- Clips (out/review_tests/layering_engine_2026-12-04/, 1080p, both orientations, audio): 1 outro V4 + V1 100%; 2 outro V4 + V1 50%; 3 chorus V1 + V3 35%; 4 slow build V2 + V3 35% then + V1 25% from 3:02. Frame counts right. My dominance measure: chorus resembles V1 0.83 / V3 0.80 (V3 at 35% still shows about as much as V1: adding light before the lens gives a layer more weight than my composite's 35% did, which read 0.94 / 0.67); slow build V2 0.95 / V3 0.42; outro V4 0.97-0.98 / V1 0.84-0.88. No white-out (near-white 0.0-0.1%).
- For the user: watch the four clips; strengths can be turned in the editor ([ and ]).

## 2026-12-04 19:32 IST (reviewer) USER: "These look good. Now, can you build me my music video / visualizer?" Arrangement written from the whiteboard; full render started.

- "These look good" = the four engine-layered clips (out/review_tests/layering_engine_2026-12-04/).
- viz/song.toml REPLACED by the whiteboard plan (the user asked for the video to be built). Their previous file: out/arrangements/song_before_whiteboard_plan_20261204_1931.toml. Made by scratchpad/final/make_arrangement.py (validated; write/re-read equal).
- 12 stretches, starts on the bar lines from the stems: 0.0 V4 (set prism.string_length 0.03) | 14.70 V4 (0.07) | 29.24 V4 | 43.79 V1 | 72.88 V3 | 87.42 V1 + V3 35% (the user's chorus set: drive.kick 1.0, drive.flash 3.0, light.exposure 0.13) | 116.52 V4 | 123.79 V2 (hard cut) | 138.33 V3 | 167.42 V2 + V3 35% | 181.97 V2 + V3 35% + V1 25% | 211.06 V4 + V1 100% (the user's outro set pulse.min_gap 0.3). Hard cuts inside the V4 build and into V2; 0.6 s mixes elsewhere. Fade [225, 245] kept. Hand-overs land 0.03-0.13 s after their bar lines.
- My assumptions, to tell the user: opening build = V4 clip 4 (their pick); "a lil V1 or V4" = V1 at 25% (the clip they approved); outro = V4 + V1 at full strength (clip 1; they did not choose between 1 and 2); the old V4 burst at 124.943 s dropped (that time is now inside V2).
- Full render: viz/dev/full_song.sh 1080 TMG_arranged_2026-12-04 -> out/full/TMG_arranged_2026-12-04_{16x9,9x16}.mp4 (background). Then check frames at every boundary and in every part before handing over.

## 2026-12-04 19:56 IST (reviewer) Full video rendered from the whiteboard arrangement and checked.

- out/full/TMG_arranged_2026-12-04_16x9.mp4 (1920x1080) and _9x16.mp4 (1080x1920): 7440 frames, 248.0 s, HEVC + ALAC, 1.2 GB each. Render 1319 s (177 ms/frame), peak RSS 346 MB, GPU textures 395 MB.
- Frame scan (every frame at 160x90): all 12 parts present in order; no white-outs (1 near-white frame, in the slow build); black frames only where the song itself drops out (0:14.1-0:14.6, 0:22.7, 0:24.5, 0:28.1-0:29.1, 1:59.6-2:03.3 in four short runs) and after the fade (from 4:01.8). Biggest frame-to-frame changes are V2's own scene changes inside the slow build.
- Brightest part: slow build 2:47-3:31 (mean level 134-138 of 255), as in the clip the user approved.
- Contact sheet: out/full/TMG_arranged_2026-12-04_contact_every_4s_16x9.jpg.
- Not done: nobody has watched it in motion or with sound; frames only.
- viz/song.toml now holds this arrangement (previous: out/arrangements/song_before_whiteboard_plan_20261204_1931.toml). A re-render of the whole song takes about 22 minutes.

## 2026-12-04 20:24 IST (reviewer) 4K render time measured (user asked; wants 9:16 only).

- 1080p full song: 1319 s (22 min), one pass writes both orientations (9:16 = the 16:9 master rotated, render.py portrait()).
- Test: 2 s clips (60 frames, --both, final tier, out/full/full_song.toml) per kind of section, ms/frame at 1080p -> 2160p:
  V4 104 -> 427; V1 144 -> 629; V3 113 -> 557; V1+V3 208 -> 995; V2 55 -> 227; V2+V3 170 -> 607; V2+V3+V1 327 -> 1141; V4+V1 210 -> 943.
- Weighted by each kind's seconds in the arrangement: 1080p 165 ms/frame = 1231 s (real run 1319 s, so the method reads 7% low); 4K 700 ms/frame = 5205 s, x1.07 = about 5600 s = 93 min. 4K costs 4.2x.
- 4K memory: engine textures 729 MB (one look), 1396 MB (two), 2062 MB (three); process RSS up to 802 MB, ffmpeg 223 MB each.
- 4K hand-over between two layered parts (210.4-211.4 s): 1657 ms/frame, completed; swap in use went 5875 -> 6399 MB of 7168 MB (swap was already that full before the test, from other apps).
- Not measured: a render that writes only the 9:16 file (render.py always writes the 16:9 too). Export bitrate is fixed at 40M whatever the size.
- Logs: scratchpad time4k/log_1080.txt, log_2160.txt (session scratchpad, may be cleared).

## 2026-12-04 20:37 IST (reviewer) User's notes on the first full video; step 13 briefed.

User, verbatim: "Okay sit on the 4K render a few notes: 1. Right now the transition between different styles of clips is too abrupt. Feels weird. Feels chopped together. I want it to be seamless 2. Right now, the viz reacts the most to the beats, and during quiet moments, I want it to do so as is. But when my vocals exist, I want my vocals to be the main driver of the audio reactivity, with the beats being secondary (hence why I also gave you the stems). Let's make a 1080p version of this, and once I'm happy, let's do the 4K render"

- 4K is on hold until they are happy with a 1080p version.
- Note 2 -> builder, briefs/step13_voice_leads.md (sent 20:42). Measured first: vocal stems align with the song to the sample; voice sings 43.7-115.5 s and 145.0-217.2 s (continuous inside, gaps < 0.9 s); syllable starts 4.1-5.4 a second, only 25-40% within 40 ms of a beat pulse; all four looks take their reactions from peaks of "pump" today. Design: voice pulses at full strength, beat reactions x beat_share (0.35, my starting number) while the voice leads; one-off changes (V4 shape, V2 scene cut) follow whichever leads; bass layer scaled like the beats; [voice] lead = 0 must equal today's frames.
- Note 1 -> me. Hand-overs today: 0.6 s picture mixes (8 of them) and 3 hard cuts (14.70, 29.24, 123.79 s). Reasoning: mixing the two looks in the light instead of mixing finished pictures would look almost the same for a symmetric fade, so the lever is the length of the mix, which is the existing per-stretch "crossover". Testing 2 bars (3.64 s) and 4 bars (7.27 s) on the hand-overs at 43.79, 72.88, 87.42, 138.33 s in scratchpad handover/ (copy of snapshot step 12). No engine work planned for this.
- Scratch: scratchpad vocal/measure.py + voice.npz; scratchpad handover/ (make.py, run.sh, clips/).

## 2026-12-04 20:42 IST (reviewer) Hand-over length tested: going with 2 bars.

- Rendered the hand-overs at 43.79, 72.88, 87.42, 138.33 s with every crossover at 2 bars (3.636 s) and at 4 bars (7.273 s), 720p, from a scratch copy of snapshot step 12. Clips and sheets (rows: now 0.6 s / 2 bars / 4 bars): out/review_tests/handover_length_2026-12-04/.
- Frame-to-frame change does not separate the versions (each look's own flashes are larger than the mix), so this is a judgement from the frames: at 0.6 s the picture is one look, then the other within about 20 frames; at 2 and 4 bars the new look comes up through the old one.
- Choice: 2 bars for all 11 hand-overs, including the three that are hard cuts today (14.70, 29.24, 123.79 s). Reason for not 4 bars: the shortest stretch is 4 bars (116.52-123.79 s); a 4-bar mix out of it would start as the mix into it ends, and timeline.sections_at would jump. 2 bars leaves no overlapping mixes.
- Open: the user named 2:04 "Complete vibe switch"; it becomes a 2-bar blend like the rest. One number to turn back to a cut.
- To do after the builder ends step 13 (it reads viz/song.toml for its clips): set crossover = 3.636 on stretches 2-12 in viz/song.toml (backup first), then the full 1080p render.

## 2026-12-04 21:17 IST (builder session, step 13: while the voice sings, the voice leads the reactions)
- Brief briefs/step13_voice_leads.md. viz/voice.py (new): five vocal stems x [voice] stems gains (track 3 at 0.5) -> viz/voice.npz (files.voice; 25 ms level + librosa onset strength, 300 Hz). params.Voice: lead curve (level > -30 dB under its p95, gaps < 1.0 s held, smoothstep ease 0.3 s outside the sung blocks, x [voice] lead) and voice pulses (onset peaks while singing, Pulses' picking, strengths in units of its p95 while singing). Pulses: one merged list per look, voice x w, beat x (1 - w x 0.65), `draw` = place in [beat, voice] so per-pulse draws are made per list (voice from its own streams, never shifting a beat's draw); lead_t = voice where w >= 0.5, beat elsewhere. Drive on merged list; Prism states on lead_t with numbers beat j -> j+1, voice m -> n_beat+1+m; Crystal schedule on beat pulses then cuts on non-leading beat pulses moved to the nearest leading pulse (52 scenes either way); bass layer x beat factor; hand-overs land on the first leading pulse; editor snaps keep beat pulses only. No look settings, no arrangement changed; song.toml only read (md5 80e71e26...).
- Lead blocks: 1 over 43.73-115.55 and 144.98-217.19 s. 773 voice pulses, 5.3-5.5/s, strengths median 0.81 (beat 0.65-0.80).
- lead = 0: frame values identical on 7440/7440 frames for all 8 look settings in the arrangement vs step 12 code; timeline windows 150/150, 45/45, 45/45, 660/660; V1 on/off 300/300, V2 1200/1200, V3 600/600, V4 600/600, both orientations. lead = 1: timeline 0-43 s 1290/1290; V4 proof 600/600; silent-part beat pulses same times, strengths, draws, V4 states, V2 lights; curves bit-identical from 4 s after the voice stops.
- Evidence (top 30 brightness rises per clip): lead 1 93-100% within 60 ms after a syllable (chance 30-35%); lead 0 100% after a beat.
- For the user: sung parts react about twice as much (summed pulse strength/s 1.7-3.1 -> 4.4-5.9; V1 calm vocals phase/s 2.85 -> 4.99; flash means ~2x; slow build mean level 151 -> 166, worst frame 9.5% near-white). Lever: [voice] lead < 1. Outro 211.1-217.2 s: V4 changes shape 5.5/s instead of the outro's 2.2/s (voice pulses ignore pulse.min_gap 0.3; not changed, user's call).
- test_arrangement fails on the current song.toml at its first check, on step 12 code too (hard-coded for the old 7-stretch arrangement); 40/40 on step 13 code with that arrangement in a scratch copy.
- Clips out/review_tests/voice_leads_2026-12-04/ (1 calm vocals V1 50-62, 2 bridge V3 76-86, 3 V3 150-162, 4 slow build V2+V3+V1 186-198; 1080p, both orientations). Report reports/phase_8.md. Snapshot snapshots/20261204_2117_step13_voice_leads.

## 2026-12-04 21:20 IST (reviewer) Step 13 reviewed: built as briefed; my brief was wrong on the amount. 13b sent. Hand-overs set to 2 bars.

- Builder's step 13 (reports/phase_8.md, snapshot 20261204_2117_step13_voice_leads): read the params.py diff; clean. lead = 0 identical to step 12 by its proofs (not rerun by me yet; will rerun after 13b).
- Flaw in my brief, found by the builder: voice pulses at full strength plus beats at 35% doubles the reaction in sung parts (pulse strength per second 1.7-3.1 -> 4.4-5.9; V1 75% faster; slow build mean 151 -> 166, worst frame 9.5% near-white). The user asked for another driver, not more reaction.
- 13b (briefs/step13b_keep_the_amount.md): voice pulses scaled per look so the total stays what the beat gave, (1 - beat_share) of it from the voice; voice pulses picked with each look's own pulse.min_gap and prominence (keeps the outro's 0.3 s); the bass layer's lost part taken over by the voice's level at the same mean; beat_share 0.25 (mine); test_arrangement.py gets its own fixture.
- viz/song.toml at 21:20: crossover 3.636 on stretches 2-12 (was 0 / 0.6). Backup: out/arrangements/song_before_2bar_handovers_20261204_2120.toml. Nothing else changed in it.

## 2026-12-04 21:46 IST (builder session, step 13b: the voice leads, the amount of reaction stays)
- Brief briefs/step13b_keep_the_amount.md. Voice pulses now picked per look from Voice.onset with the look's own [pulse] min_gap/prominence ([voice] min_gap/prominence removed). Pulses.voice_scale per look setting = (1 - beat_share) x beat sum / voice sum where the voice fully leads (V4 0.396, V1/V2/V3 0.436, outro V4 0.467); voice strength x w x voice_scale. Params.bass_curve: bass curve x (1 - w x 0.75) + w x 0.75 x voice level (followed with sub_fast/sub_swell attack/release, scaled to the bass curve's mean where the voice fully leads). beat_share 0.25. dev/test_arrangement.py on its own fixture viz/dev/fixtures/arrangement.toml (the old 7-stretch arrangement), 40/40, checks the song file untouched. No look settings, no arrangement changed; fresh frozen song.toml (md5 a0718431..., 2-bar hand-overs) only read.
- lead 0 = step 12: frame values 7440/7440 x 8 look settings; windows 150/45/45/660 all equal; V1 on/off 300/300, V2 1200/1200, V3 600/600, V4 600/600. lead 1: per-look frame values identical to 43.43 s; rendered timeline identical frames 0-1206 (to 40.22 s) then differs: the 2-bar mix into V1 starts 3.636 s before its landing, which is the first syllable (43.880) instead of the beat (43.860). Silent-part pulses, draws, V4 states, V2 lights unchanged; V4 proof 600/600.
- Totals where the voice fully leads, whole song, lead 0 -> 1: pulse strength, phase/s, flash, bass gain, swell within 0.2% for every look setting; arm/centre flares -4..+7%. Per sung part pulse strength -19% (outro) .. +37% (V3 vocals come in, where the beat was quietest). A syllable hits 1.85-2.3x a beat but ~half an old beat (0.37 vs 0.72); median top rises 15-50% lower. Outro V4 shape changes 2.4/s (lead 0 2.2/s).
- Evidence lead 1: 83-100% of the 30 biggest rises after a voice pulse; mean level 46.3->46.4, 86.3->86.8, 61.3->68.9, 151.3->154.6; worst near-white frame 0.2-0.7%.
- Clips re-rendered (same names) in out/review_tests/voice_leads_2026-12-04/; step 13 clips + evidence in first_version_twice_the_reaction/. Report: 13b section in reports/phase_8.md. Snapshot snapshots/20261204_2146_step13b_keep_the_amount.

## 2026-12-04 21:48 IST (reviewer) Step 13b reviewed and accepted; full 1080p render started.

- Builder's 13b (reports/phase_8.md "13b", snapshot 20261204_2146_step13b_keep_the_amount): total reaction per look kept within 0.2% over the sung time, voice gives 75% (beat_share 0.25); voice pulses use each look's own pulse.min_gap/prominence (outro V4 2.4 shape changes a second while sung, was 5.5 in step 13); bass layer's share taken over by the voice's level at the same mean.
- My own checks: frame values of V1-V4 (default settings, every 3rd frame of the song) with lead = 0 are identical to step 12's code (scratch copy of the snapshot); with lead = 1 they first differ at 43.5-43.8 s. dev/test_arrangement.py 40/40 on its fixture. viz/song.toml md5 a0718431 = the builder's frozen copy (2-bar hand-overs). Looked at the builder's contact sheet of the four clips: each look as expected.
- Known and accepted, to tell the user: per sung part the total is not exact (one constant per look): "Vocals come in" 145-167 s +37% (its beat was the quietest), outro's sung 6 s -19%, bridge -11%. A syllable's hit is about half the size a beat's was (more of them per second): median of the 30 biggest brightness rises 15-50% lower than before.
- Full render started: viz/dev/full_song.sh 1080 TMG_voice_leads_2bar_handovers_2026-12-04 -> out/full/. Log: scratchpad rev13/full_render.log.

## 2026-12-04 22:16 IST (reviewer) Second full 1080p video rendered and checked (voice leads, 2-bar hand-overs).

- out/full/TMG_voice_leads_2bar_handovers_2026-12-04_16x9.mp4 (1920x1080) and _9x16.mp4 (1080x1920): 7440 frames, 248.0 s, HEVC + ALAC, 1.26 GB each. Render 1434 s (193 ms/frame). Contact sheet: out/full/TMG_voice_leads_2bar_handovers_2026-12-04_contact_every_4s_16x9.jpg. Code = snapshot 20261204_2146_step13b_keep_the_amount; arrangement = viz/song.toml md5 a0718431.
- Frame scan against the first video (every frame, 160x90; scratchpad rev13/scan.py): black runs identical (the song's dropouts and after the fade); no frame over 20% near-white; mean level per part within a few units except "V4 intro-like" 116.5-123.8 s 42 -> 53 (V2 mixing in) and "Vocals come in" 64 -> 73 (the +37% the builder reported).
- Voice sync on the final file (30 biggest brightness rises per sung window, share within 70 ms after a voice pulse, old -> new): V1 46-70 s 53% -> 100%; V3 75-83 s 47% -> 93%; V3 148-166 s 37% -> 100%; V2 184-207 s 43% -> 100%. Median size of those rises: 18.0 -> 10.3, 33.0 -> 23.3, 38.6 -> 27.7, 62.5 -> 35.9 (smaller hits, more of them).
- Biggest frame-to-frame change around each hand-over, old -> new: 72.88 57 -> 34; 87.42 72 -> 31; 167.42 83 -> 37; 211.06 74 -> 31; 181.97 83 -> 64; 123.79 67 -> 131. The last is not a fault of the mix: V2 is already bright (level 120-143) when the song's last dropout (123.17-123.27 s) cuts to black. For the user to judge; crossover on the stretch at 123.79 back to 0 would restore the cut.
- Not done: nobody has watched it in motion or with sound. 4K on hold until the user is happy (9:16 only, about 1.5 hours).

## 2026-12-04 22:26 IST (reviewer) User on the 2-bar hand-overs; build-up hand-over prototyped in scratch.

User, verbatim: "It needs to be slower right now it feels like a crossfade and they evenly fade. Maybe the incoming clip fades in slower and then the outgoing clip is faster? Idk"

- Prototype in scratchpad fade/ (copy of snapshot 13b, timeline.py patched; NOT in viz/): Timeline.looks_at(i, t) adds time-dependent layers through the step-12 light sum. Before a bar line the incoming stretch's looks come up in the outgoing picture's light over FADE_IN (smoothstep, ending where the existing crossover starts); the existing crossover (set to 1 bar) then only swaps the lens while both are at full; after the landing the outgoing looks leave the incoming picture over FADE_OUT. A look in both stretches takes the larger of its two strengths. Env vars TMG_FADE_IN / TMG_FADE_OUT (s).
- Test clips rendering: excerpt 29-93 s (hand-overs at 43.79, 72.88, 87.42), 720p, both orientations: in 4 bars / out 1 bar, and in 8 bars / out 2 bars. Reference = same excerpt cut from the current full video. Folder: out/review_tests/handover_shape_2026-12-04/.
- If the user picks one: brief the builder to build it properly (per-stretch settings, editor, tests), then re-render the full 1080p.

## 2026-12-04 22:32 IST (reviewer) Build-up hand-over test clips ready for the user.

- out/review_tests/handover_shape_2026-12-04/: 1 = current full video (even 2-bar crossfade), 2 = in 4 bars / out 1 bar, 3 = in 8 bars / out 2 bars; excerpt 0:29-1:33 (hand-overs at 0:44, 1:13, 1:27), 720p, both orientations, with audio. 2 and 3 come from the scratch prototype (scratchpad fade/), not from viz/.
- Measured (160x90... 240x135 frames): mean level around each bar line, even 2 bars / version 2 / version 3: 0:44 41 / 60 / 60; 1:13 79 / 100 / 100; 1:27 83 / 110 / 110 (both looks at full strength there, so the picture swells into the bar line). Worst near-white frame 6.8% (at 0:29-0:36 where two V4 stages overlap); elsewhere under 5%.
- Seen in the frame sheets: V3 is far brighter than V1, so at 1:13 it is plainly visible 6 s (version 2) or 10 s (version 3) before the bar line; V1 coming up behind V4 at 0:44 stays subtle until the last 2-3 s.
- Waiting for the user's pick before briefing the builder.

## 2026-12-05 00:38 IST: phone copies of the hand-over shape clips
User is away from the computer and asked how to see the clips. Made H.264 720x1280 6 Mbit/s AAC copies of the three 9:16 clips in `out/review_tests/handover_shape_2026-12-04/phone/` (48 MB each, originals 165-319 MB) and sent them with SendUserFile. Still waiting for their pick (2, 3 or other lengths). 4K still on hold.

## 2026-12-05 00:50 IST: phone copies delivered
SendUserFile has a 30 MiB limit: the first copies (h264_videotoolbox 6 Mbit/s, 48 MiB) were refused. Re-encoded with libx264 slow, 3100k video + 160k AAC = 25 MiB each (same folder, overwritten) and all three were delivered. User offered Google Drive (connector just connected) as an alternative; not needed. For future clips to the phone: keep each under 30 MiB (about 3.2 Mbit/s total per minute of 720p).

## 2026-12-05 00:46 IST (reviewer) User picked the hand-over shape; step 14 briefed.

User, verbatim, after watching the three phone clips: "Let's go with 8 bars in , 3 bars out?"

- Brief: briefs/step14_handover_build_up.md, sent to the builder (tmg-viz-build). New optional per-stretch settings `fade_in` / `fade_out` (s) beside `crossover`; rules: build-up from max(S - fade_in, landing of the stretch before) to S; swap S..L with both pictures holding both stretches' looks at full; leave from L to min(L + fade_out, next swap start); same key takes the larger strength; fail fast on an empty window. The 1-bar swap and the squeeze rules are mine, the 8 and 3 bars are the user's.
- Candidate arrangement (read only for the builder): out/arrangements/song_8in_3out_candidate_20261205.toml = viz/song.toml with fade_in 14.545, crossover 1.818, fade_out 5.455 on all 11 hand-overs. Does not load until step 14 is built. viz/song.toml untouched so far (md5 a0718431...).
- Consequences told to the user: in 8-bar parts the build-up takes the whole part (7 bars); the 4-bar part (116.5-123.8 s) never shows its look alone (old one leaves over 3 bars while V2 arrives over the same 3). Up to 4 engines at once there and around 211 s: builder measures 4K memory for that.
- Next: review the builder's result (guard rails, clips 100-130 s and 196-220 s), copy the candidate over viz/song.toml (backup first), run `dev/full_song.sh 1080 NAME` from viz/, check, send to the user. They are away from the computer: SendUserFile limit is 30 MiB, so send the 9:16 in parts (about 60 s each at 3.1 Mbit/s) or use Google Drive, which they offered. 4K still on hold.

## 2026-12-05 00:56 IST (reviewer) User lifts the 4K hold; overnight run.

User, verbatim: "Nah. it's alright I'm going to go to bed now. Once this is done, render the 4K version for me. Fingers crossed, I will like it when I wake up in the morning and come home to look at it on my PC"

- "Nah" = no iCloud copy. Google Drive is not reachable from this session (connector list has only Claude Docs; cannot be enabled from here). They will watch on the Mac in the morning, so no phone parts needed.
- Standing order for tonight, no further OK needed: step 14 review -> candidate arrangement into viz/song.toml (backup first) -> full 1080p -> check -> 4K. They only want the 9:16 in 4K. One render at a time.
- Machine: on AC power, sleep prevented (keep-awake requested until session idle), 135 GB free.
- Open for the 4K: encoder bitrate is a fixed 40M (fine at 1080p; 4 times the pixels at 4K: decide when I get there, in my own settings copy, not in timeline.toml); memory with 4 engines at 2160p (builder measures in step 14).
- 00:56 IST: watchdog cron job 07590e64 (hourly at :17, session-only) re-wakes this session overnight in case a builder or render notice is lost. Delete it with CronDelete once the 4K is checked.

## 2026-12-05 01:01 IST (reviewer) Disk clean-up at the user's request.

User: "If there are any purgable snapshots or tests we don't need, clear those for me will you?" (135 GiB free, project 57 GiB).

- Moved 30 GB into `~/.Trash/TMG Viz cleanup 2026-12-05/` (mv, nothing deleted; the user empties the Trash). Manifest with original paths: out/cleanup_2026-12-05_moved_to_trash.txt. Project folder now 38 GB.
- Moved: the three pre-arrangement full-song renders (TMG_full_1080p30 v1+v2, preview_540p), voice_leads first_version_twice_the_reaction, handover_length_2026-12-04, out/patches/v2+v3 superseded_* folders, out/phase2/v2/rounds and v3/rounds (looks rebuilt in steps 5-10), and 16 old folders of my scratchpad (11 GB).
- Kept on purpose: snapshots (96 MB in all), the two full videos the user commented on, every folder a proof script reads (out/phase2/v4/rounds, v1, v4/checks, out/patches/checks, review_tests v3_speed / v2_camera / haze), current review clips, scratchpad fade / rev13 / vocal.
- Not looked at closely, possible further 10 GB: out/phase2/v4/checks/r04_proof_step2..11d and the older stepNN_proof folders of v2/v3 (old proof outputs).

## 2026-12-05 01:18 IST (builder) Step 14 built: hand-over = build-up, swap, leave (fade_in / fade_out per stretch).

- Brief: briefs/step14_handover_build_up.md. Report: reports/phase_9.md. Snapshot: snapshots/20261205_0118_step14_handover_build_up (no song.toml).
- Code: timeline.py fade_windows() + Timeline.looks_at(i, t) (keys_at, prepare, render use it; set_arrangement is atomic and raises on a window with no room); arrangement.py fade_in / fade_out (written in time order, only when present; split's new boundary gets neither; first stretch refuses them); editor.py refuses an edit with no room unsaved, draws build-up / leave wedges on the strip; dev/editor_vs_render_fades.py (new); test_arrangement 65/65 with its fixture (fades on 5 hand-overs, a V3 layer on the last stretch, rewritten through dumps).
- Choice made: the swap holds the other stretch's looks only on a side with a fade (old picture gets the arriving looks iff fade_in > 0, new picture the leaving looks iff fade_out > 0); keeps no-fade arrangements identical.
- Proofs: no fades = snapshot 13b (900/900 frames, the 4 usual windows); candidate = reviewer's prototype in 8 windows (240/240), differs only in the squeezed leave 116.60-122.00 s (by design); 8 clip frames = stills in own processes; editor = render at 5 times.
- Candidate numbers: 4 looks at once at 116.60-122.00 and 194.73-216.57 s; worst near-white 9.96% at 122.25 s (swap into V2); outro landing mean 149 -> 152 (today 81 -> 61). 1080p 301 ms/frame, 774 MB textures at 4 looks; 2160p 1222 ms/frame, 2728 MB textures, ran with ~0.9 GB pushed to swap (system free 16% at lowest).
- Clips: out/review_tests/handover_8in_3out_2026-12-05/1_chorus_into_4-bar_part_into_V2_100-130s_*.mp4, 2_slow_build_into_outro_196-220s_*.mp4 (720p, both orientations). Not watched in motion.
- viz/song.toml untouched (md5 a0718431). Candidate read from frozen copy (scratch candidate_frozen_step14.toml, md5 085ee850).

## 2026-12-05 01:15 IST (reviewer) Step 14 reviewed and accepted; arrangement in place; full 1080p rendering.

- Builder's step 14 (reports/phase_9.md, snapshot 20261205_0118_step14_handover_build_up): read the timeline.py and arrangement.py diffs (clean: fade_windows + looks_at, rules as briefed; one choice of the builder's: a picture holds the other stretch's looks through the swap only on a side that has a fade, which keeps no-fade arrangements identical). Ran dev/test_arrangement.py myself: 65/65. Read its proof log: no fades = snapshot 13b on 150/45/45/660 frames; candidate = my prototype on 240/240 frames in 8 windows, differs only in the squeezed leave at 118-119 s as intended. Looked at both contact sheets: sensible. Not rerun by me: the frame proofs.
- Its numbers to remember: 4 looks at once at 116.6-122.0 and 194.7-216.6 s; worst near-white 9.96% at 122.25 s; outro now opens at the slow build's brightness (149 -> 152 where the 2-bar mix gave 81 -> 61; V2 gone by 216.6 s) - follows from 8 in / 3 out, for the user to judge; 7 of 11 build-ups squeezed. 4K with 4 looks: 1.22 s/frame, engine textures 2.73 GB, memory free down to 16%, 0.9 GB to swap, ran to the end.
- viz/song.toml is now the 8-in / 3-out arrangement, written through arrangement.save (md5 e049678c...). Backup of the 2-bar version: out/arrangements/song_before_8in_3out_20261205_0120.toml (md5 a0718431...).
- Full 1080p rendering in the background since 01:20 (task bjbja9tvj): out/full/TMG_build_up_handovers_8in_3out_2026-12-05_{16x9,9x16}.mp4, log in scratchpad rev14/full_1080p.log. Next: scan it (black runs, near-white, levels per part, hand-over changes) with scratchpad rev13/scan.py, then the 4K.

## 2026-12-05 01:51 IST (reviewer) Full 1080p with 8-in / 3-out hand-overs checked; 4K rendering.

- 1080p: out/full/TMG_build_up_handovers_8in_3out_2026-12-05_{16x9,9x16}.mp4 (7440 frames, 248 s, HEVC main10 40.6 Mbit/s + ALAC, 1.26 GB each) + contact sheet ..._contact_every_4s_16x9.jpg. Render took 31 min (251 ms/frame; the 2-bar version took 24).
- Scan against the 2-bar video (every frame at 160x90; scratchpad rev14/scan.py, output rev14/scan.txt): black runs identical (the song's dropouts and after the fade); no frame over 10% near-white (worst 9.4% at 122.25 s); voice still leads (93-100% of the 30 biggest rises per sung window follow a voice pulse).
- Mean level per part, 2-bar -> 8-in/3-out: 28->38, 37->51, 44->57, 46->64 (V1 calm vocals), 83->98 (bridge), 72->81 (chorus), 53->99 (4-bar V4 part: three stretches' looks the whole time), 47->64 (V2), 73->104 (V3 vocals come in), 140->143, 138->146, outro 56->78 (opens at 138->143 where the 2-bar mix gave 74->55). The whole video is brighter and busier because most of it now has a neighbour arriving or leaving. For the user to judge.
- Biggest frame change at 123.79 went 131 -> 167 (the song's last dropout cuts a brighter picture to black), at 167.42 37 -> 68. Not faults.
- Looked at the contact sheet: hand-overs read as gradual, nothing broken. Not watched in motion or with sound.
- 4K: one-second test at 121.5-122.5 s, both orientations, bitrate 100M (my technical call: 40M at 4 times the pixels would be a quarter of the bits per pixel; set in a scratch settings copy rev14/full_song_4k.toml, timeline.toml untouched): Main 10, 103 Mbit/s, 1127 ms/frame. Full 4K started 01:51 in the background (task bgm8mpt35), log rev14/full_4k.log; expected about 2.2 hours. Output: out/full/TMG_build_up_handovers_8in_3out_2026-12-05_4K_{9x16,16x9}.mp4 (render.py always writes the 16:9 too; the user only asked for 9:16). After it: ffprobe both, scan the 9:16 against the 1080p, delete watchdog job 07590e64.

## 2026-12-05 03:59 IST (reviewer) 4K rendered and checked. Overnight run complete.

- 4K: out/full/TMG_build_up_handovers_8in_3out_2026-12-05_4K_9x16.mp4 (2160x3840) and ..._4K_16x9.mp4 (3840x2160, by-product; the user only asked for 9:16). 7440 frames, 248 s, HEVC Main 10 at 98 Mbit/s + ALAC 44.1 kHz stereo, 3.04 GB each. Render took 2 h 06 min (1016 ms/frame, both orientations); engine textures peaked at 1396 MB reported at exit, memory free 20-32% during the run, no failure.
- Check against the 1080p 9:16, every frame at 90x160 (scratchpad rev14/scan4k.py, scan4k.txt): 7440 frames each; mean level 81.45 vs 81.49, per-frame level difference mean 0.23 / max 2.75, correlation 0.99997; black runs identical; worst near-white 9.6% at 122.25 s (1080p 9.1%). Looked at full-resolution crops at 60 s and 190 s: smooth gradients, fine grain, no blocking.
- Watchdog cron job 07590e64 deleted. Builder standing by, told not to render until it hears from me.
- State for the morning: viz/ = snapshot 20261205_0118_step14_handover_build_up + viz/song.toml with fade_in 14.545 / crossover 1.818 / fade_out 5.455 on all 11 hand-overs. Nobody has watched any of these videos in motion or with sound. For the user to judge: the hand-overs themselves; the whole video being brighter and busier (most of it has a neighbour arriving or leaving); the outro opening at the slow build's brightness; the 4-bar part at 1:57-2:04 holding three parts' looks. If they like it, 30 GB sits in the Trash folder "TMG Viz cleanup 2026-12-05" for them to empty.

## 2026-12-05 11:17 IST — Pushed to GitHub, repo made public (reviewer)

User: "upload all the code we built to GitHub following the same style of naming convention I usually do", then "also make it public", then "Make it public, and link my music video here: https://youtu.be/KWgMi7qYRPQ".

- Repo: https://github.com/AmoghShet/TMG-Viz (public, branch `main`). The project folder is now a git repository; `origin` is that repo.
- Named after their recent repos (`Ember-Viz`, `Inverse-Shadow-Depth-Viz`): Title-Case with hyphens ending in `-Viz`, a one-line description, first commit "Name: description", no licence, no topics, created private and then made public.
- In: `viz/` (code, shaders, settings, `song.toml`, palettes, dev checks), `stems/*.py`, `refs/motion_study/` scripts and findings, `PLAN.md`, `briefs/`, `reports/`, `NOTES.md`, the three analysis files with their two charts, a new `README.md` and `.gitignore`. 152 files, 2.4 MB.
- Out (`.gitignore`): audio and stems, `*.npz` / `*.npy` feature files (made again by `viz/analyze.py` and `viz/voice.py`), `out/`, `snapshots/`, reference frames and screenshots under `refs/`, `.venv/`, `.claude/`.
- Scanned the committed files before pushing: no keys, tokens or email addresses. They do name the album ("Dysthymic" [LP], track 6, the cover art) and the iCloud folder path of the song; I asked, and the user chose public with those in.
- The music video link is in the README's first lines and in the repo's About link. The About link is my addition.
- Layout left as it is (`viz/`, `NOTES.md` not renamed to their `NOTES_<name>_log.md` pattern): the builder session, the scripts and the settings point at these paths.
- `dev/test_arrangement.py`: 65 checks pass on the committed state. Nothing was rendered.
