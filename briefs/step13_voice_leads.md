# Step 13: while the voice sings, the voice leads the reactions

Written 2026-12-04 20:40 IST by the reviewer. For the builder. Time box: about 2 hours; if it is taking longer, stop and report where it stands. Do not change any look's settings.

## Why

The user watched the first full video (`out/full/TMG_arranged_2026-12-04_*.mp4`) and said:

> "Right now, the viz reacts the most to the beats, and during quiet moments, I want it to do so as is. But when my vocals exist, I want my vocals to be the main driver of the audio reactivity, with the beats being secondary (hence why I also gave you the stems)"

No new kind of reaction. The reactions each look already has stay as they are; what changes is what sets them off while the voice is singing.

## What is there now (read, don't take my word)

- Every look reacts through one pulse list (`params.Pulses`): the peaks of `pump`, the low end of the full mix. 3.5 to 4.3 pulses a second through most of the song.
- A pulse sets off: the phase kick, the flash, V1's arm flares and centre flare, the tint, V2's glints and light direction, V4's new shape state. V2's scene cuts are moved onto pulses. Hand-overs land on the first pulse of the new stretch.
- V2, V3 and V4 also have the bass layer (`[looks.*.bass]`): brightness, and in V4 size, follow each bass note.

## What I measured (script: `/private/tmp/claude-501/s/610200751643/scratchpad/vocal/measure.py`, may be gone; redo what you need)

- The vocal stems are `stems/audio/vocal track 1.wav` … `5.wav`, 44.1 kHz stereo, the song's length. They line up with the song file to the sample (instrumental stem + vocals against the master: lag 0 samples, correlation 0.94).
- Each stem was exported at its own level. Vocal 3 is about 6 dB hotter in its file than in the mix; use it at half gain. The others as they are.
- The summed voice is above -30 dB (relative to its own 95th percentile level, 25 ms windows) during **43.7–115.5 s** and **145.0–217.2 s**. Inside those two blocks the gaps are short (almost all under 0.25 s, none over 0.9 s). Outside them there are only four faint single chops (23.8, 30.9, 34.4, 39.9 s), below that level. Those do not count as the voice singing (my call, I will tell the user).
- Starts of sung syllables and notes (peaks of librosa's onset strength on the summed voice, picked the way `Pulses` picks: 9-sample smoothing, min gap 0.12 s, prominence 0.05): 4.1 to 5.4 a second in the sung parts. Only 25 to 40% of them fall within 40 ms of a beat pulse. The voice has its own rhythm, so this will be visible.

## What to build

**1. The voice's signals**, worked out from the five stems by an analysis script in `viz/` and saved beside `features.npz`, at the same 300 Hz rate. The stems and their gains are named in `timeline.toml`.
- Voice pulses: the start of each sung syllable or note, with a strength on the same scale as the beat pulses (so a strong syllable hits like a strong beat). Onset strength worked for me; if you find something that marks syllable starts better, use it and say why.
- How much the voice leads at each moment, 0 to 1: 0 where it is silent, 1 while it sings, held through the short gaps between syllables, eased in and out (not a step).

**2. Settings**, a new `[voice]` section in `timeline.toml` (for the whole song, not per look):

| Setting | Start value | Meaning |
|---|---|---|
| `lead` | 1.0 | how far the voice takes over while it sings. 0 = the visualiser exactly as it is today |
| `beat_share` | 0.35 | how much of the beat's reactions is left while the voice fully leads |
| threshold, hold, ease, pulse picking | from the measurements above | yours to name |

`beat_share = 0.35` is my starting number, not the user's. They will judge it in the video.

**3. Behaviour.** With `w` = `lead` × (how much the voice leads at that moment):
- **What a pulse does with a size** (kick, flash, arm flares, centre flare, tint, V2's glints): happens on voice pulses at strength × `w`, and on beat pulses at strength × (1 − `w` × (1 − `beat_share`)). So with the voice silent it is today's picture; with the voice singing, syllables hit at full strength and beats at 35%.
- **What a pulse does once, with no size** (V4 takes a new shape state, V2's scene cuts land on it, a hand-over lands on it): follows whichever leads at that moment. Voice pulses where `w` ≥ 0.5, beat pulses elsewhere.
- **The bass layer** (brightness and swell on each bass note): × (1 − `w` × (1 − `beat_share`)).
- Unchanged: the slow follow of loudness (`level_curve`, the core), the song's silence cuts, the fade, layers (a layer still takes its base look's flash, step 12).

How you carry this through `Pulses`, `Drive`, `Prism` and `Crystal` is yours. One pulse list per look with a strength and a "leads" mark per pulse is what I would try first.

**4. The editor and the live window** use the same code and need no new keys.

## Guard rails

- `lead = 0`: every frame identical to today's code. Check the usual windows (123.5–128.5 s, 167.0–168.5 s, 211.0–212.5 s, 224–246 s of the timeline) and the V1 to V4 proofs.
- `lead = 1`: timeline frames 0–43 s identical to today's (the voice has not sung yet).
- `lead = 1`, wherever the voice is silent (0–43.6, 116.6–144.9, 218.3–248 s): the beat pulses are the same pulses as today, with the same strengths, and each sets off the same things as today. Watch the per-pulse random draws and state numbers: they are indexed by pulse number today (V4's shape per state, V1's arm picks, tints), so adding voice pulses earlier in the song must not shift what a later beat pulse draws. Frames after the first sung block cannot be identical in V1 and V4 (the kicks during the singing leave the flame at a different phase); that is expected. Say what you verified instead.
- Frames stay computable from their time alone.
- No new dependency (librosa and scipy are already there).

## Evidence that it works

For each clip below, at `lead = 0` and at `lead = 1`: take the 30 frames with the largest rise in mean brightness over the frame before, and report what share of them come within 60 ms after a voice pulse, and what share within 60 ms after a beat pulse. Also report, per sung part of the song, voice pulses and beat pulses per second and their summed strengths after the scaling above.

## Clips for me to review

With `viz/song.toml` as it is (read only), 1080p final, both orientations, into `out/review_tests/voice_leads_2026-12-04/`, named in plain words with the time range and the looks:

1. 50–62 s: V1, "Calm vocals"
2. 76–86 s: V3, "Bridge"
3. 150–162 s: V3 after the voice comes in
4. 186–198 s: V2 + V3 + V1, the slow build

## Do not

- Write `viz/song.toml` or open the editor on it with saving on. I will lengthen its hand-overs myself after you finish (the user's other note); do not build anything for hand-overs.
- Change any look's settings, or the arrangement.
- Re-render the full song.
- Render while another render is running: I have test clips rendering from a scratch copy until about 20:50. Check `pgrep -f rawvideo` first. 8 GB machine, one render at a time.

## Deliver

Report (`reports/phase_8.md`), a timestamped NOTES.md entry (append only), a snapshot. End your turn.
