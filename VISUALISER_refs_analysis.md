# Reference Visualisers: Analysis

**Analysed:** 2026-12-03 23:30–23:45 IST. Method: ffprobe, frame extraction, and per-frame measurements of luminance, frame-difference motion, mirror symmetry, hue histograms and flash periodicity. For V1 and V2, which have audio, I also cross-correlated the visuals with the audio RMS and onset envelope. I looked at the frames myself. The style descriptions are interpretation and the numbers are measured.
**Reference frames:** `refs/` (one `vN_contact.jpg` contact sheet per video, plus full-resolution `vN_tXX.jpg` stills).
**Context:** these are references for a visualiser for "Today's Modern Graves" (see `TMG_analysis.md`).

## Verdict first

All four clips share one look: **additive light on near-black, soft volumetric glow, with no hard geometry and no literal spectrum bars**. Two of them (V1, V4) are built around a **centred anamorphic cross flare**. That is the strongest candidate motif for TMG's mono, centred, dread-filled intro. The audio-reactive clips respond to the **loudness envelope, smoothed and about 200–300 ms late**. They don't hit transients, so the motion feels like breathing rather than twitching. Their palette is **cool violet/blue**, while TMG's artwork is **ember orange on black**. That is the main design decision to make (see §6).

---

## 1. Files

| ID | File (Downloads) | Size / fps | Length | Audio |
|---|---|---|---|---|
| V1 | `AQP8gx…K4.mp4` | 720×1280 (9:16) @30 | 13.8 s | yes, ~129 BPM |
| V2 | `AQPuWU…O80.mp4` | 1276×718 (16:9) @30 | 41.9 s | yes, ~138 BPM (low confidence) |
| V3 | `AQOCDv…bq4.mp4` | 720×960 (3:4) @30 | 6.7 s | none |
| V4 | `AQOSHh…Ro4.mp4` | 720×960 (3:4) @30 | 32.0 s | none |

## 2. Measurements

| | V1 Nebula cross | V2 Bokeh rain | V3 Silk ribbons | V4 Prism cross |
|---|---|---|---|---|
| Mean luminance (0–1) | 0.14 | 0.25 (range 0.00–0.79) | 0.39 | 0.10 |
| Near-black pixels | 26% | 15% | 0% | 40% |
| Motion (mean abs frame diff) | 0.013 (slow) | 0.051 | 0.072 (fastest) | 0.024 |
| Left-right / top-bottom symmetry | 0.88 / 0.85 | 0.00 / 0.36 | 0.38 / 0.57 | 0.76 / 0.77 |
| Brightest point | dead centre (0.50, 0.50) | upper-middle | centre-low | dead centre |
| Dominant hues (lit pixels) | blue 43%, violet 36% | orange/amber 55%, then green, pink | azure 65%, blue/pink | violet/magenta 94% |
| Saturation (lit pixels) | 0.28 | 0.22 | 0.44 | 0.28 |
| Flash rhythm | median 0.23 s | irregular | strongly periodic (autocorr r=0.62) | median 0.37 s, weak |
| Audio → luminance | r=0.56 at **+300 ms lag** | r=0.51 at **+200 ms lag** | n/a | n/a |
| Onsets → motion | ≈0 (no transient sync) | ≈0 | n/a | n/a |

## 3. Per-clip notes

### V1: Nebula cross (`refs/v1_t01.jpg`, `refs/v1_contact.jpg`)
- A thin **horizontal and vertical light streak** (anamorphic lens-flare cross) is pinned at the frame centre. Wispy **smoke/nebula volumes** (blue, lavender, occasional amber) churn around it.
- The volumes change shape continuously, which reads as fluid-sim or curl-noise advection, while the cross stays put. That gives a stable anchor with organic motion around it.
- **Audio link:** brightness follows the song's RMS with about 300 ms lag. Flicker peaks fall about 0.23 s apart, which matches **eighth notes at the measured ~129 BPM** (0.233 s). So there's a subtle 8th-note shimmer on top of the slow envelope (medium confidence).
- The high symmetry figure mostly comes from the centred radial glow, not literal mirroring.

### V2: Bokeh rain (`refs/v2_t10.jpg`, `refs/v2_t26.jpg`, `refs/v2_contact.jpg`)
- **Thousands of defocused particles** (bokeh discs plus sharp sparks with short vertical streaks) drift through **dark vertical bars**, like light through slats or tree trunks. There's a soft **horizontal band**, and the top and bottom halves look loosely reflected (TB symmetry 0.36; I can't tell if it's a true mirror).
- It has the clearest **arc of the four**: almost black for 0–7 s, a bloom at ~8 s, rising through a warm amber/olive middle, a peak at **32.6 s** (white/teal blowout), then a fade to black by ~40 s. **The colour grade shifts through the piece**: violet → copper → olive/gold → teal/green → lilac → black.
- **Audio link:** brightness tracks RMS with about 200 ms lag (r=0.51). Particle motion doesn't follow onsets.
- It's the warmest palette here and the closest to TMG's ember artwork.

### V3: Silk ribbons (`refs/v3_t03.jpg`, `refs/v3_contact.jpg`)
- **Translucent, fibrous ribbon sheets** (like aurora or silk fabric) in azure and magenta cross diagonally. Fine filament texture, with a few horizontal anamorphic streaks.
- The camera barely moves. Energy comes from **periodic white blowouts where the ribbons cross** (strong periodicity, 0.37 s intervals with an accent about every 0.57 s; brightest at 4.9 s). These were probably synced to music that was stripped from the export (inference).
- It's the brightest and most saturated clip with no true black. **It's the least "TMG"**: too clean and pretty for the dread of the intro, but a candidate for the climax.

### V4: Prism cross (`refs/v4_t04.jpg`, `refs/v4_t22.jpg`, `refs/v4_contact.jpg`)
- The same idea as V1 but **sparser and darker** (40% near-black). A sharp **violet/magenta cross flare** sits at the centre, with **vertical light shafts and dust**, and the horizontal arm smears into a thin "horizon".
- Occasional **bursts**: at ~4.9 s a spray of iridescent green/yellow fibres explodes from the centre (the brightest frame), and at ~26 s there's a smaller one. The rest is slow morphing of the shafts and horizon.
- **The most restrained clip and the best match to TMG's intro and outro**: centred, mono-feeling, mostly black, with rare events.

## 4. The shared visual grammar

1. **Black is the canvas.** Light is added on top, so blend modes are additive or screen and there's never a lit background.
2. **One anchor plus organic motion around it.** A fixed centre flare (V1/V4) or a fixed diagonal crossing (V3) keeps the image calm while noise fields move.
3. **Lens language:** anamorphic streaks, bloom/glare, bokeh, chromatic fringing. These make it read like photographed light rather than CG.
4. **Audio drives brightness and density, not position.** It's smoothed (attack/release in the hundreds of ms) and lags the music. There's no frame-accurate kick hitting.
5. **Rare punctuation events** (V4's fibre burst, V3's blowouts, V2's 32 s peak) carry the drama. Constant reactivity would cheapen them.

## 5. Mapping to "Today's Modern Graves" (proposal; extrapolated)

| TMG section (from `TMG_analysis.md`) | Visual treatment drawn from the refs |
|---|---|
| Intro 0:00–0:44: mono, pumping, F/G♭ rub, dropouts at 0:14 and 0:24 | **V4 cross**, narrow and centred, mostly black. Pulse brightness with the side-chain pump. **Hard cut to black** on the audio dropouts. |
| A 0:44–1:27: stereo widens, descending bass | The **horizontal arm widens** with the stereo width (side/mid 0.01 → 0.2). V1 nebula volumes start to fill in. |
| Lift 1:27–2:07, noise riser ~2:00 | More density and brightness. The riser triggers a **V4-style burst** from the centre. |
| Breakdown 2:07–2:47: low-pass sweep | **Tie the image blur or low-pass to the audio centroid** (224 → 1300 Hz): start defocused (V2 bokeh), and sharpen as the filter opens. This is the widest section, so it gets the widest frame. |
| Climax 2:47–3:31 | Full-frame. Possibly **V3 ribbon crossings with blowouts** on the downbeats. |
| Fade 3:31–4:08 | Shrink back to the single V4 cross, then fade to black. This bookends the intro, as the audio does. |

Useful audio features for driving this (all computable offline): RMS envelope (smoothed, ~250 ms), side/mid ratio (width), spectral centroid (sharpness/brightness), and the section boundaries. Beat-grid shimmer is only possible after the **120 vs ~132 BPM question** is settled.

## 6. Open decisions and pushback

- **Palette:** the refs are cool violet/blue, while the album art and title (embers, dysthymia) say warm orange on black. I recommend **ember orange/amber as the main colour, with V4's violet as a cold accent for the Phrygian G♭ moments**. Copying the refs' palette outright would disconnect the visualiser from the record.
- **Aspect ratio:** the refs are 9:16, 16:9 and 3:4. Decide the delivery format first, because the centred cross works in any of them but V2's bars need width.
- **Render path:** I'm guessing the refs came from After Effects plugins such as Trapcode-style particles and flares, or from TouchDesigner (low confidence). On this machine (8 GB, 5-core GPU), a **GLSL/WebGL fragment shader with offline audio features rendered frame by frame** is light and deterministic. Real-time with live audio analysis is possible but not needed for a fixed track.
- **Restraint:** these refs only work because most of each frame is black and the motion is slow. Resist making every bar audio-reactive.

---

**Update 2026-12-03 23:52 IST:** the palette recommendation in §6 was rejected by the user. The references' own colours are the spec. §5 and §6 are superseded by `PLAN.md`.
