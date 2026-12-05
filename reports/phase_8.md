# Phase 8 report (step 13): while the voice sings, the voice leads the reactions

**Written:** 2026-12-04 21:20 IST · **Builder session** · Brief: `briefs/step13_voice_leads.md`. No look's settings and no arrangement changed. `viz/song.toml` was only read (md5 `80e71e26…` before and after).

## Status

Built as briefed. While the voice sings, syllable starts set off each look's existing reactions, and the beat drops to 35%. A `[voice]` section in `timeline.toml` controls it.

- **`lead = 0`:** every frame equals step 12's.
- **`lead = 1`:** frames equal step 12's up to 43.4 s. Wherever the voice is silent, the beat pulses are the same pulses as before, with the same strengths and draws, and they set off the same things.
- **In the sung parts at `lead = 1`:**
  - 93–100% of the 30 biggest brightness jumps in each clip come within 60 ms after a syllable. By chance it would be 30–35%.
  - At `lead = 0` it is 20–33%, and 100% of the jumps follow a beat.

**Judgement calls for the user (from what was built, not changed):**
1. **The sung parts react about twice as much.** Syllables come 5.3–5.5 a second at full strength, while the beats came 2.9–4.2 a second. The summed pulse strength per second goes from 1.7–3.1 to 4.4–5.9.
   - V1 in "Calm vocals" moves 75% faster (phase per second 2.85 → 4.99).
   - The flash averages about double in every look.
   - The slow build is brighter: mean level 151 → 166 of 255, and its worst frame has 9.5% near-white pixels against 0.8%.
   - The lever in the settings is `[voice] lead`. Below 1 it weakens the syllables and gives the beat back part of its strength; for example, 0.6 gives syllables 60% and beats 61%. `beat_share` alone changes little, because the beats are now the smaller part.
2. **Outro, 211.1–217.2 s:** the brief says one-off changes follow whichever pulse leads, so V4 takes a new shape on each syllable.
   - That is 5.5 shape changes a second, where the outro's own `pulse.min_gap = 0.3` gave 2.2 a second. The calm the user set for the outro is gone until the voice stops at 217.2 s.
   - The voice pulses could honour each look's `pulse.min_gap`, but that is not built: it is the user's call.

## What changed

**`viz/voice.py`** (new, analysis): sums the five vocal stems with their gains from `[voice] stems` (track 3 at 0.5).
- It writes `viz/voice.npz` (`files.voice`) beside `features.npz`: the voice's 25 ms level and its onset strength (librosa, as `features.npz` has for the mix), at 300 Hz.
- It fails if a stem does not have the song's exact length, rate and channels. All five match to the sample.
- Run as `.venv/bin/python viz/voice.py viz/timeline.toml` from `viz/`, already done. The file is 0.6 MB.

**`[voice]` in `viz/timeline.toml`:**

| Setting | Value | Meaning |
|---|---|---|
| `lead` | 1.0 | how far the voice takes over while it sings; 0 = as before |
| `beat_share` | 0.35 | what is left of the beat's reactions while the voice fully leads |
| `threshold_db` | -30 | the voice sings where its level is above this (dB under its own 95th percentile) |
| `hold` | 1.0 s | gaps between sung notes shorter than this count as singing |
| `ease` | 0.3 s | the lead rises over this before the voice starts and falls over this after it stops |
| `min_gap`, `prominence` | 0.12 s, 0.05 | how voice pulses are picked, as the beat pulses are |

The two signals are worked out when the settings load, from `voice.npz`. A setting can therefore be changed without re-running the analysis.

**`viz/params.py`:**
- **`Voice`: how much the voice leads.** 1 while it sings, eased in over the 0.3 s before the voice starts and out over the 0.3 s after it stops (smoothstep). This keeps the voice at full lead from its first syllable to its last.
  - Result: lead above 0 over 43.43–115.85 s and 144.68–217.49 s, and exactly 1 over 43.73–115.55 s and 144.98–217.19 s (your measurement: 43.7–115.5 and 145.0–217.2).
- **`Voice`: voice pulses.** Peaks of the voice's onset strength while it sings, in units of its 95th percentile over the sung samples (as the pump is), picked like the beat pulses.
  - 773 pulses, 5.3–5.5 a second, of which 31–33% fall within 40 ms of a beat pulse.
  - Their strengths match the beat's: median 0.81, 90th percentile 1.05, against the beat's 0.65–0.80 and 0.99–1.19 in the same parts.
  - Onset strength kept: it already marks syllable and note starts, and the strengths came out on the beat's scale without a correction.
- **`Pulses`: one list per look.** Every beat pulse and voice pulse with a strength above 0, in time order.
  - Strengths are scaled as the brief says: voice × w, beat × (1 − w × 0.65).
  - Each pulse keeps `draw`, its place in [beat pulses, voice pulses]. The per-pulse random draws are made separately for each list, the voice's from its own random streams. So the voice never shifts a beat pulse's tint, flare picks, flare widths and strengths, centre flare, V2 light direction or V4 shape.
  - `lead_t` lists the pulses that set off one-off changes: voice pulses where w ≥ 0.5, beat pulses elsewhere.
- **`Drive`** (kick, flash, arm flares, centre flare, tint): runs on the merged list. Its draws are made per list, in the order they have always been drawn.
- **`Prism`** (V4): a new state on each leading pulse. A state's number, which is its flame phase and its seed in the shader, belongs to its pulse: beat pulse j → j + 1 as before, voice pulse m → beats + 1 + m.
- **`Crystal`** (V2):
  - The scene schedule is still made on the beat pulses. A cut that lands on a beat pulse that does not lead then moves to the nearest leading pulse.
  - So the number of scenes and each scene's draws never change: 52 scenes either way, and 31 cuts in 145.8–216.6 s move by up to 147 ms.
  - The glints take the last three pulses of the merged list.
- **Bass layer:** brightness and swell × (1 − w × 0.65).
- **Unchanged:** the loudness follow, the core, silence cuts, the fade, and layers (a layer still takes its base look's flash). The mix's onset-hit flash stays as it was; it is not a pulse and is off in every look.

**`viz/timeline.py`:** a hand-over lands on the first leading pulse of the new stretch. At `lead = 1` five landings move by 4–87 ms onto syllables. At 181.97 s a syllable falls on the same beat pulse, so that landing stays put. Nothing else about hand-overs changed.

**`viz/editor.py`:** one line. Snapping keeps using the beat pulses (`pulses.beat_t`), so syllables did not become snap points and the snap list is the same as before.

No new dependency: SciPy (`scipy.ndimage`) and librosa were already there.

## Checks

**`lead = 0` equals step 12.** Step 12's code ran from a scratch copy of `snapshots/20261204_1904_step12_layered_looks` with a frozen copy of `song.toml`.
- Frame values (`Params.frame_for_index`) are identical on all 7440 frames for every look setting in the arrangement. That is 8 settings: V4 ×3, V1, the chorus V1, V3, V2 and the outro V4.
- Rendered timeline windows at 540p equal step 12's on every frame: 123.5–128.5 s (150/150), 167.0–168.5 s (45/45), 211.0–212.5 s (45/45), 224–246 s (660/660).
- Look proofs, both orientations: V1 with the centre flare 300/300, without it 300/300, V2 1200/1200, V3 600/600, V4 (r04) 600/600.

**`lead = 1`:**
- **0–43 s:** the timeline equals step 12 on 1290/1290 frames. Frame values are identical up to 43.43 s for every look (43.73 s for V1). The V4 proof (0–20 s, no voice) is 600/600 in both orientations.
- **Silent parts (0–43.4, 115.9–144.7, 217.5–248 s), per look setting:**
  - Every beat pulse there has the same time, strength and tint as before: 418 for V4, 393 for V1, V2 and V3, 193 for the outro V4.
  - The kick, flash, centre-flare and arm-flare curves are bit-identical from 4 s after the voice stops. Inside those 4 s the tails of the last sung-part pulses still differ, by up to 0.5 in kick rate and 0.31 in arm flare.
  - V4: each of the 419 states on silent beat pulses has the same number, start, shape and parameters as before.
  - V2: the lights on silent beat pulses are the same.
- **Whole frames:** V2 and V3 are identical again from 119.2–119.4 s to 144.7 s, and from 221.0–221.3 s to the end (V2 has one more differing frame at 221.1 s). V1 and V4 cannot be, because the kicks during the singing leave their flame at another phase, as the brief expects.
- **Hand-overs land:** 43.860 → 43.880, 72.963 → 72.967, 87.497 → 87.447, 167.520 → 167.433, 211.193 → 211.107 s. 116.600, 138.363 and 182.020 s are unchanged.

**Editor:** `dev/test_arrangement.py` fails on the first check against the current `song.toml`, on step 12's code too. It assumes the 7-stretch arrangement it was written for, with the stretch at 50 s as stretch 1. On a scratch copy of step 13's code with that arrangement (`out/arrangements/song_before_whiteboard_plan_20261204_1931.toml`), 40/40 pass.

## Evidence

At 640×360 final density, from the timeline with the frozen `song.toml`. For each clip: the 30 frames with the biggest rise in mean brightness over the frame before, and the share of them within 60 ms after a pulse ("chance" = the share of all the clip's frames that are):

| Clip | lead | After a voice pulse | After a beat pulse | Both | Median rise |
|---|---|---|---|---|---|
| 1 Calm vocals, V1, 50–62 s | 0 | 20% (chance 35%) | 100% (chance 22%) | 20% | 0.060 |
| | 1 | 100% | 27% | 27% | 0.058 |
| 2 Bridge, V3, 76–86 s | 0 | 30% (chance 30%) | 100% (chance 25%) | 30% | 0.186 |
| | 1 | 93% | 47% | 40% | 0.123 |
| 3 After the voice comes in, V3, 150–162 s | 0 | 33% (chance 31%) | 100% (chance 16%) | 33% | 0.104 |
| | 1 | 100% | 20% | 20% | 0.123 |
| 4 Slow build, V2 + V3 + V1, 186–198 s | 0 | 33% (chance 34%) | 100% (chance 24%) | 33% | 0.193 |
| | 1 | 100% | 40% | 40% | 0.191 |

The "after a beat pulse" shares at `lead = 1` are near chance plus the 31–33% of syllables that fall on a beat.

Per sung part, where the voice fully leads, for the stretch's base look (pulses per second, summed strength per second):

| Part | Seconds | Voice | Beat at lead 1 | Beat at lead 0 |
|---|---|---|---|---|
| V1 "Calm vocals" 43.8–72.9 | 29.1 | 5.47, 4.84 | 3.82, 1.00 | 3.82, 2.86 |
| V3 "Bridge" 72.9–87.4 | 14.5 | 5.37, 4.59 | 3.99, 1.10 | 3.99, 3.14 |
| V1 + V3 35% "Chorus" 87.4–115.5 | 28.1 | 5.33, 4.50 | 3.52, 0.88 | 3.52, 2.53 |
| V3 "Vocals come in" 145.0–167.4 | 22.4 | 5.30, 4.43 | 2.90, 0.60 | 2.90, 1.72 |
| V2 + V3 35% "Slow build" 167.4–182.0 | 14.5 | 5.36, 4.87 | 3.51, 0.95 | 3.51, 2.71 |
| V2 + V3 35% + V1 25% 182.0–211.1 | 29.1 | 5.29, 4.29 | 4.16, 1.00 | 4.16, 2.85 |
| V4 + V1 100% "Outro" 211.1–217.2 | 6.1 | 5.55, 3.79 | 2.28, 0.59 | 2.28, 1.68 |

What it does to the picture (part means, lead 0 → 1):
- **Phase per second:** V1 calm vocals 2.85 → 4.99. V2 and V3 are unchanged, because they have no kick.
- **Pulse flash:** V1 0.26 → 0.53; V3 bridge 0.34 → 0.62; V3 vocals 0.19 → 0.54; V2 slow build 0.32 → 0.60.
- **Bass layer gain:** V3 bridge 1.41 → 1.14; V2 slow build 1.73 → 1.26.

From the rendered clips against the first full video at the same seconds:
- Calm vocals: mean level 47 → 53; frame-to-frame change 3.8 → 5.5.
- Slow build: mean level 151 → 166; near-white pixels 0.05% → 0.18% on average, worst frame 0.8% → 9.5%.

## Clips

In `out/review_tests/voice_leads_2026-12-04/`: `song.toml` as it is (frozen copy, read only), `lead = 1`, 1080p final, both orientations, with audio:
1. `1_calm_vocals_0m50-1m02_V1_{16x9,9x16}.mp4` (360 frames)
2. `2_bridge_1m16-1m26_V3_*` (300)
3. `3_after_the_voice_comes_in_2m30-2m42_V3_*` (360)
4. `4_slow_build_3m06-3m18_V2_plus_V3_35_plus_V1_25_*` (360)

Render speed was 186 / 162 / 161 / 396 ms per frame. The contact sheet is `contact_sheet_every_2s_16x9.jpg`. The "before" for each clip is the same seconds of `out/full/TMG_arranged_2026-12-04_*.mp4`.

**Files:** `proof/proof.txt` (rendered guard rails), `evidence.txt`, `motion_and_flash.txt`, `test_arrangement*.txt`, and the scripts (`proof/run.sh`, `evidence.py`, `make_clips.py`, `settings/make.py`).

## Not done

- No full-song render.
- Nothing for hand-overs beyond landing on the leading pulse.
- `dev/test_arrangement.py` still assumes the old arrangement. Making it independent of the arrangement is a small follow-up.

# 13b: the voice leads, but the amount of reaction stays what it was

**Written:** 2026-12-04 21:46 IST · **Builder session** · Brief: `briefs/step13b_keep_the_amount.md`.
- No look settings and no arrangement changed.
- `viz/song.toml` was only read: a fresh frozen copy, md5 `a0718431…`, with the 2-bar hand-overs.

## Status

Built as briefed. While the voice fully leads, each look's total reaction equals what the beat gave, and the voice gives 75% of it (`beat_share = 0.25`).
- **Whole-song totals, `lead = 0` against `lead = 1`, every look setting:** pulse strength, phase per second, flash, bass-layer gain and swell all match within 0.2%. The arm and centre flares fire on a random share of pulses and match within −4% to +7%.
- **Hit size:** a syllable hits 1.85–2.3× as hard as a beat.
- **Outro:** syllables now follow V4's own `min_gap = 0.3`, so in its sung part V4 changes shape 2.4 times a second. Before the voice led it was 2.2; in step 13 it was 5.5.
- **Guard rails:** `lead = 0` still equals step 12 on every frame. The arrangement test now runs on its own fixture: 40/40.

**For the user to judge:**
1. **Per sung part the totals are not exact.** One constant per look keeps the whole-song total; per part, pulse strength goes −19% to +37%.
   - The biggest is "Vocals come in" (V3, 145–167 s): +37%, mean level 61 → 69. The beat there was the quietest of any sung part (1.7 against 2.5–3.1), so the voice brings it up to roughly the others.
   - The outro's sung 6 s are −19%, the bridge −11%, the slow build −10% to +3%.
   - Exact totals per part would need one constant per stretch. That is not built.
2. **Hits are softer and more frequent.** Syllables outnumber beats (V1: 5.4 against 3.7 a second), so a syllable hits about half as hard as a beat did before the voice led (0.37 against 0.72). The median of each clip's 30 biggest brightness rises is 15–50% lower than at `lead = 0` (V1 15.3 → 9.1 of 255, bridge 46.5 → 23.1).
   - Raising `beat_share` would let the beat keep more of its punch, but give the voice less of the lead.

## What changed

**`viz/params.py`:**
- **Pulse picking moved to each look.** `Voice` no longer picks pulses. It keeps the voice's onset strength (`onset`), its level, and `full` (where it fully leads, whatever `lead` is). `Pulses` picks the voice pulses from `onset` with the look's own `[pulse] min_gap` and `prominence`.
  - Voice pulses where the voice fully leads, by look setting: 5.4 a second (V1, V2, V3, min_gap 0.12), 6.3 (V4, 0.1), 2.4 (outro V4, 0.3).
- **`voice_scale`, per look setting.** It is (1 − `beat_share`) × the beat pulses' summed strength where the voice fully leads ÷ the voice pulses' there:
  - V4 0.396; V1, V2 and V3 0.436; outro V4 0.467.
  - A voice pulse's strength is its own × w × `voice_scale`. Beat pulses keep step 13's × (1 − w × (1 − `beat_share`)). The total is then the beat's whatever `lead` is.
- **The bass layer: the voice takes over its share.** `Params.bass_curve` gives the bass curve × (1 − w × 0.75) plus w × 0.75 × the voice's level.
  - The voice's level is followed with the bass curve's own attack and release (`sub_fast` 0.02/0.15 s, `sub_swell` 0.02/0.22 s).
  - One constant per curve gives it the bass curve's mean where the voice fully leads.
  - Brightness and swell use it. At w = 0 it is the bass curve exactly.

**`viz/timeline.toml` `[voice]`:** `min_gap` and `prominence` removed; `beat_share = 0.25`; the header comment says what is kept.

**`viz/dev/test_arrangement.py`** runs on its own fixture, `viz/dev/fixtures/arrangement.toml`: the 7-stretch arrangement the checks were written for, copied from `out/arrangements/song_before_whiteboard_plan_20261204_1931.toml`. It also checks that the song's file is left untouched. 40/40 pass with the current `song.toml` in place.

## Checks

**`lead = 0` equals step 12.** Step 12's code ran from a scratch copy with the new frozen `song.toml`.
- Frame values are identical on 7440/7440 frames for all 8 look settings in the arrangement.
- Rendered timeline windows match on every frame: 150/150, 45/45, 45/45, 660/660.
- Look proofs, both orientations: V1 with the centre flare 300/300, without it 300/300, V2 1200/1200, V3 600/600, V4 600/600.

**`lead = 1`:**
- **Frame values per look:** identical to step 12 up to 43.43 s (43.73 s for V1).
- **The rendered timeline:** equals step 12 on frames 0–1206 (up to 40.22 s). From frame 1207 (40.25 s) it differs.
  - This is new with the 2-bar hand-overs: the mix into V1 at 43.79 s starts 3.636 s before its landing.
  - That landing is the first syllable at `lead = 1` (43.880 s) and the first beat pulse at `lead = 0` (43.860 s). The whole 3.6 s mix therefore runs 20 ms later.
  - Landing on the leading pulse is step 13's rule. Keeping 0–43 s identical would need hand-overs to land on beat pulses regardless of who leads; I did not change that.
- **V4 proof** (0–20 s): 600/600 in both orientations.
- **Silent parts, per look setting:** each beat pulse has the same time, strength, tint and draws (418 for V4, 393 for V1, V2 and V3, 193 for the outro V4). The reaction curves are bit-identical from 4 s after the voice stops.
- **States and scenes:** V4 states on silent beat pulses are unchanged (419; 194 for the outro). V2 still has 52 scenes, and its lights on silent beat pulses are unchanged.
- **Hand-overs land:** 43.860 → 43.880, 72.963 → 72.967, 87.497 → 87.447, 167.520 → 167.433, 211.193 → 211.107 s. The other six are unchanged.

## Amounts

Where the voice fully leads (143.0 s), `lead = 0` → `lead = 1`, from `amounts.txt`:

| Look setting | Pulse strength/s | Phase/s | Flash | Bass gain | Swell | Arm flares | Centre |
|---|---|---|---|---|---|---|---|
| V4 (×3 settings) | 2.763 → 2.763 | 2.808 → 2.808 | 0.248 → 0.247 | 2.198 → 2.198 | 1.078 → 1.078 | −4.0% | – |
| V1 | 2.636 → 2.636 | 2.690 → 2.689 | 0.236 → 0.236 | – | – | −1.8% | −2.3% |
| V1 chorus set | 2.636 → 2.636 | 3.500 → 3.498 | 0.236 → 0.236 | – | – | −1.8% | −2.3% |
| V3 | 2.636 → 2.636 | 0.250 → 0.250 | 0.284 → 0.283 | 1.479 → 1.479 | – | +1.2% | −2.3% |
| V2 | 2.636 → 2.636 | 0.500 → 0.500 | 0.298 → 0.298 | 1.719 → 1.719 | – | +7.3% | −0.7% |
| Outro V4 (min_gap 0.3) | 1.378 → 1.378 | 1.800 → 1.801 | 0.123 → 0.123 | 2.198 → 2.198 | 1.078 → 1.078 | −1.7% | – |

Per sung part (base look of the stretch), pulse strength / flash / bass gain:

| Part | Pulse strength | Flash | Bass gain |
|---|---|---|---|
| V1 "Calm vocals" 43.8–72.9 | −1.4% | −1.2% | – |
| V3 "Bridge" 72.9–87.4 | −11.3% | −10.8% | −2.4% |
| V1 "Chorus" 87.4–115.5 | +2.6% | +2.4% | – |
| V3 "Vocals come in" 145.0–167.4 | +37.4% | +36.3% | +9.7% |
| V2 "Slow build" 167.4–182.0 | +3.3% | +3.4% | +2.3% |
| V2 "Slow build + V1" 182.0–211.1 | −9.5% | −9.4% | +15.7% |
| V4 "Outro" 211.1–217.2 | −19.1% | −20.8% | −1.5% |

V1's phase per second in calm vocals: 2.849 → 2.828 (in step 13: 4.99).

## Evidence

From `evidence.txt`: 640×360, final density, the timeline with the frozen `song.toml`. Voice pulses are each look's own.

| Clip | lead | Biggest rises after a voice pulse (chance) | After a beat pulse (chance) | Median rise | Mean level | Near-white, worst frame | Frame-to-frame change |
|---|---|---|---|---|---|---|---|
| 1 Calm vocals V1 | 0 | 20% (35%) | 100% (22%) | 15.3 | 46.3 | 0.7% | 3.60 |
| | 1 | 97% | 43% | 9.1 | 46.4 | 0.5% | 3.35 |
| 2 Bridge V3 | 0 | 30% (30%) | 100% (25%) | 46.5 | 86.3 | 2.0% | 10.71 |
| | 1 | 83% | 60% | 23.1 | 86.8 | 0.2% | 8.56 |
| 3 Voice comes in V3 | 0 | 33% (31%) | 100% (16%) | 26.4 | 61.3 | 0.4% | 5.46 |
| | 1 | 100% | 20% | 22.2 | 68.9 | 0.2% | 7.00 |
| 4 Slow build V2 + V3 + V1 | 0 | 33% (34%) | 100% (24%) | 49.3 | 151.3 | 1.0% | 12.82 |
| | 1 | 100% | 40% | 32.7 | 154.6 | 0.7% | 10.04 |

Clip 2 ends inside the 2-bar mix into the chorus, at both leads.

## Clips

Re-rendered into `out/review_tests/voice_leads_2026-12-04/` under the same names, 1080p final, both orientations, with audio:
- `1_calm_vocals_0m50-1m02_V1`, `2_bridge_1m16-1m26_V3`, `3_after_the_voice_comes_in_2m30-2m42_V3`, `4_slow_build_3m06-3m18_V2_plus_V3_35_plus_V1_25`.
- Frame counts 360/300/360/360. The contact sheet is `contact_sheet_every_2s_16x9.jpg`.
- The first version (step 13, twice the reaction), with its evidence, proofs and logs, is in `first_version_twice_the_reaction/`.

**Files:** `amounts.txt`, `hit_sizes.txt`, `evidence.txt`, `proof/proof.txt`, `test_arrangement.txt`, and the scripts `amounts.py`, `evidence.py`, `proof/run.sh`, `make_clips.py`, `settings/make.py`.

## Not done

- No full-song render.
- No per-stretch scaling.
- Nothing more for hand-overs.
