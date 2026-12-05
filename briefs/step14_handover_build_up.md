# Step 14: a hand-over is a slow build-up, a short swap, and a faster leave

Written 2026-12-05 00:50 IST by the reviewer. For the builder. Time box: about 1.5 hours; if it is taking longer, stop and report where it stands. Do not change any look's settings.

## Why

The user watched the second full video (every hand-over an even 2-bar mix of the two finished pictures) and said:

> "It needs to be slower right now it feels like a crossfade and they evenly fade. Maybe the incoming clip fades in slower and then the outgoing clip is faster? Idk"

I prototyped that in a scratch copy of snapshot 13b and showed them three excerpts (`out/review_tests/handover_shape_2026-12-04/`: 1 = the even mix, 2 = 4 bars in / 1 bar out, 3 = 8 bars in / 2 bars out). After watching they said:

> "Let's go with 8 bars in , 3 bars out?"

So this step builds the prototype's hand-over into the engine properly, as a per-stretch setting.

## What the prototype does (the behaviour the user picked)

The incoming look does not fade in as a finished picture. It grows inside the current picture through the step-12 light sum (as a layer whose strength changes with time), both looks are at full strength at the bar line, and then the old look drops out of the new picture the same way. The existing `crossover` (set to 1 bar in the test) only changes the lens over while both looks are at full.

The patch, for reference (`/private/tmp/claude-501/s/610200751643/scratchpad/fade/viz/timeline.py`, may be gone; env vars stood in for settings):

```python
def looks_at(self, i, t):
    own = self.looks_of(i)
    base_key = own[0][0]
    extra, order = {}, []
    def put(k, le, s):
        if k == base_key or s <= 0:
            return
        if k in extra:
            extra[k][1] = max(extra[k][1], s)
        else:
            extra[k] = [le, s]
            order.append(k)
    for k, le, s in own[1:]:
        put(k, le, s)
    ss = lambda x: (lambda y: y * y * (3 - 2 * y))(min(max(x, 0.0), 1.0))
    if FADE_IN > 0 and i + 1 < len(self.entries):
        f1 = self.from_t[i + 1]
        f0 = max(f1 - FADE_IN, self.land[i])
        if t > f0:
            a = ss((t - f0) / (f1 - f0)) if f1 > f0 else 1.0
            for k, le, s in self.looks_of(i + 1):
                put(k, le, a * (1.0 if s is None else s))
    if FADE_OUT > 0 and i > 0 and t < self.land[i] + FADE_OUT:
        b = 1 - ss((t - self.land[i]) / FADE_OUT)
        for k, le, s in self.looks_of(i - 1):
            put(k, le, b * (1.0 if s is None else s))
    return [own[0]] + [(k, extra[k][0], extra[k][1]) for k in order]
# keys_at() and render() use looks_at(i, t) in place of looks_of(i)
```

It is a prototype: global numbers, no validation, no tests, the editor knows nothing of it. The rules below are the spec; where they differ from the patch (the leave window), the rules win.

## What to build

**1. Two new optional settings per stretch** in the arrangement file, beside `crossover`, in seconds: `fade_in` and `fade_out`. Absent = 0. All three describe the hand-over *into* that stretch. Written in time order: `fade_in`, `crossover`, `fade_out`. The first stretch has no hand-over: either one above 0 there is an error.

**2. The rules.** For the hand-over into stretch i: L = its landing (as today: its first leading pulse, or its start when `crossover` = 0), S = L − `crossover` (where the swap starts).

- **Build-up**, from max(S − `fade_in`, the landing of stretch i−1) to S: stretch i's looks (its base at 1, its layers at their strengths) are drawn into stretch i−1's picture as layers, each × smoothstep(progress). So a look never starts arriving before the stretch it arrives in has itself landed; in a stretch shorter than `fade_in` the build-up takes the whole stretch.
- **Swap**, S to L: as today (the two finished pictures mix, smoothstep), but both pictures now hold both stretches' looks at full: picture i−1 = lens of i−1 on (looks of i−1 + looks of i), picture i = lens of i on (looks of i + looks of i−1). `crossover` = 0 is still a hard cut, now between those two pictures.
- **Leave**, from L to min(L + `fade_out`, where the next hand-over's swap starts): stretch i−1's looks are drawn into stretch i's picture as layers, each × (1 − smoothstep(progress)). So an old look is always gone before the next swap begins, and at most three stretches' looks are ever in one picture.
- A look (same settings key) that is in both stretches takes the larger of its two strengths; the picture's own base is never added to itself. The same look with different `set` is a different look here and both are drawn (that is what the user watched at 0:29–0:36).
- A layer still takes its base look's flash (step 12). No brightness compensation: the picture swells into the bar line because both are at full, and the user picked it after seeing that.
- Fail fast (in `Timeline.set_arrangement`, where the landings are known) if a build-up or a leave above 0 has no room at all (its window would be empty or negative).

**3. `arrangement.py`:** validate, write and read the two settings; `split` gives the new boundary neither; the other edit operations leave them as they are. Fix the file's header comment (my wording is in the candidate file below; improve it if you can).

**4. The editor** must load, show and save an arrangement with these settings without losing them, and its preview must match the render (same `Timeline` code). On its strip, show the build-up and the leave beside the existing swap marking. No new keys for editing them in this step.

**5. Engines.** More looks are in use at once and for longer (up to 4 engines with the candidate arrangement: around 116.5–123.8 s and around 211 s). `keys_at`, `prepare`, `warm` and the pool must follow what is really drawn at t. Offline render first; the live window and editor must still work, but do not tune their speed.

**6. Tests:** extend `dev/test_arrangement.py` and its fixture for the rules above (windows, the squeeze, the shared look, the error cases, the round trip through `dumps`).

## The arrangement to test with

`out/arrangements/song_8in_3out_candidate_20261205.toml` = today's `viz/song.toml` with, on every hand-over, `fade_in = 14.545` (8 bars), `crossover = 1.818` (1 bar, as in the test the user watched), `fade_out = 5.455` (3 bars). Read only. It does not load until this step is built. I will put it in place as `viz/song.toml` myself after review, and render the full song myself.

## Guard rails

- An arrangement with no `fade_in` / `fade_out` (today's `viz/song.toml`): every frame identical to snapshot `20261204_2146_step13b_keep_the_amount` (the usual windows: 123.5–128.5, 167.0–168.5, 211.0–212.5, 224–246 s).
- Frames stay computable from their time alone (a frame rendered on its own = the same frame inside a clip, inside a build-up, a swap and a leave).
- With the candidate, where the leave is not squeezed, frames should equal the prototype's (run it with `TMG_FADE_IN=14.545 TMG_FADE_OUT=5.455` and `swap1bar.toml` in that scratch folder, if it is still there). Say what you compared.
- The editor's preview frame = the render's frame at a time inside a build-up and inside a leave.

## Numbers to report

With the candidate arrangement:
- Per hand-over: the windows that result (build-up from–to, swap from–to, leave from–to), and the looks drawn at the landing.
- Per hand-over: mean level over the bar before and the bar after the landing, and the worst near-white share of any frame from build-up start to leave end.
- The most engines in use at once and where; ms per frame there at 1080p.
- At 2160p (the user wants a 4K 9:16 later, on this 8 GB machine): GPU texture bytes and ms per frame for 2 seconds at 119–121 s (4 looks at once). Just the measurement; if it does not fit, say so and stop there.

## Clips for me to review

With the candidate, 720p final, both orientations, into `out/review_tests/handover_8in_3out_2026-12-05/`, named in plain words with the time range:

1. 100–130 s: the chorus into the 4-bar part into V2 (two hand-overs, the squeezed case)
2. 196–220 s: the slow build into the outro

## Do not

- Write `viz/song.toml`, or open the editor on it with saving on.
- Change any look's settings, the voice lead, or the arrangement.
- Render the full song.
- Render while another render is running (`pgrep -f rawvideo` first). 8 GB machine, one render at a time.

## Deliver

Report (`reports/phase_9.md`), a timestamped NOTES.md entry (append only), a snapshot. End your turn.
