# Step 13b: the voice leads, but the amount of reaction stays what it was

Written 2026-12-04 21:20 IST by the reviewer. For the builder. Time box: about 45 minutes. A correction to my brief for step 13, not to your work: step 13 is built as briefed, the code reads well, and the guard rails hold.

## Why

Your report's first judgement call is the problem: "The sung parts react about twice as much" (summed pulse strength per second 1.7–3.1 → 4.4–5.9, V1 75% faster in "Calm vocals", the slow build's mean level 151 → 166 with a worst frame 9.5% near-white). The user asked for a different driver, not for more reaction:

> "when my vocals exist, I want my vocals to be the main driver of the audio reactivity, with the beats being secondary"

They approved these looks at the brightness and pace they have. So: while the voice leads, each beat-driven reaction keeps the total it had, and (1 − `beat_share`) of that total comes from the voice. `beat_share` then means what it says: the beat's share of the reaction.

Your second judgement call (the outro's calm is lost: 5.5 shape changes a second against its own `pulse.min_gap = 0.3`) goes the same way: the look's own pulse settings decide how often it reacts, whoever leads.

## Changes

**1. Pulses keep their total.** Per look setting, scale the voice pulses' strengths by one constant so that, over the time the voice fully leads, the summed strength of the voice pulses equals (1 − `beat_share`) × the summed strength the beat pulses have there at `lead = 0`. With the existing beat scaling, the total is then the same for any `lead`:
beat × (1 − w (1 − share)) + voice × w × k, with k = (1 − share) × (beat sum) / (voice sum).

**2. Voice pulses are picked with each look's own `[pulse] min_gap` and `prominence`.** Remove `min_gap` and `prominence` from `[voice]`. The outro's `pulse.min_gap = 0.3` then holds for syllables too.

**3. The bass layer keeps its total.** Today it drops to × (1 − w (1 − share)) and nothing takes its place, so sung parts of V2, V3 and V4 get dimmer on average (your numbers: V3 bridge 1.41 → 1.14, V2 slow build 1.73 → 1.26). Instead, while the voice leads, the voice's level takes over (1 − share) of it: the curve the layer follows becomes
(1 − w (1 − share)) × (bass curve) + w (1 − share) × c × (voice curve),
where the voice curve is the voice's level followed with the same attack and release as the bass curve it stands in for (`sub_fast`, `sub_swell`), and c is one constant per curve that makes the two curves' means equal over the time the voice fully leads. So the picture breathes with the voice instead of with the bass notes, at the same average brightness and swell.

**4. `beat_share = 0.25`.** With the total kept, 0.35 would make a syllable's hit only about 1.3 times a beat's; 0.25 makes it about 2 times. Still my number, not the user's.

**5. `dev/test_arrangement.py`** must not depend on what is in `viz/song.toml`: give it its own fixture arrangement so it passes on any song file.

## Guard rails (as step 13)

- `lead = 0`: every frame identical to step 12.
- `lead = 1`: frames 0–43 s identical; beat pulses in the silent parts unchanged, with the same draws.
- New: over the time the voice fully leads, per look setting in the arrangement, at `lead = 0` and `lead = 1`: summed pulse strength per second, phase per second, mean flash, mean bass-layer gain and swell. They should match within a few percent; report the numbers.

## Evidence and clips

Redo the evidence table (30 biggest brightness rises: share after a voice pulse, share after a beat pulse) and the mean level and near-white numbers for the same four clips, and re-render the four clips into the same folder (overwrite; move the old ones into a subfolder `first_version_twice_the_reaction/`).

`viz/song.toml` changed at 21:20: every hand-over is now a 2-bar mix (`crossover = 3.636`, was 0.6 or 0). That is the user's other note and is mine to do; take a fresh frozen copy. Clip 2 (76–86 s) now ends inside the mix into the chorus; that is expected.

## Do not

As step 13: no look settings, no arrangement edits, no full-song render, one render at a time.

## Deliver

Append to `reports/phase_8.md` (a "13b" section), a timestamped NOTES.md entry (append only), a snapshot. End your turn.
