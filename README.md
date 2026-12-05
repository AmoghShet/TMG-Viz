# TMG Viz (`viz`)

An audio visualizer for one song, "Today's Modern Graves": four looks made of light points, arranged along the
song, with the vocals leading the reactions.

**Music video:** https://youtu.be/KWgMi7qYRPQ

Every look is millions of tiny additive light points on black, shaped on the GPU and put through one lens and
film stage (bloom, light streaks, colour fringing, grain, dust):
- **V1, "Cross + Flare"** (`flame`): each point runs its own chaos game through a set of drifting transforms.
- **V2, "Quartz Sparkles"** (`crystal`): a rigid crystal material in depth with light moving over it, a new
  scene each bar.
- **V3, "Nebula weave"** (`ribbon`): the flame held nearly still, drawn as fibres along its sheets.
- **V4, "Random Shards"** (`prism`): flame fibres shaped into re-forming skeletons, drawn as dotted strings.

The song drives the picture from measurements made in advance:
- **Pulses** move and flash the looks. They come from the beat, and from the voice while the voice sings: the
  beat keeps `beat_share` of each reaction and the voice gives the rest, so the amount of reaction stays the same.
- **Loudness** sets the light level, and **silence** in the song cuts the picture to black.
- **Bass** drives an extra layer in the looks that have one.

The arrangement (`viz/song.toml`) says which look plays from when. A hand-over between two looks has three
parts: the arriving look builds up inside the current picture (`fade_in`), the picture changes over on a pulse
(`crossover`), and the old look then leaves (`fade_out`). A stretch can also carry other looks as layers.

Frames are stateless: any frame is computed from its time alone, so a still, a clip and the whole song give the
same picture. There is one 16:9 master, and the 9:16 version is the same picture turned 90°.

| Path | Contents |
|---|---|
| `viz/` | the app: engine, shaders, live window, section editor, export |
| `viz/timeline.toml` | every setting: the four looks, how the song drives them, quality tiers, export |
| `viz/song.toml` | the arrangement of this song (the section editor rewrites it) |
| `viz/palettes/` | each look's colours |
| `viz/dev/` | checks, proofs and studies from the build (`dev/test_arrangement.py` is the test suite) |
| `stems/` | scripts that analyse the song's stems |
| `refs/motion_study/` | scripts and findings on how the reference videos move, frame by frame |
| `PLAN.md` | the original build plan |
| `briefs/`, `reports/` | what was asked for at each step, and what was built and measured |
| `NOTES.md` | timestamped build log: every decision and number |
| `TMG_analysis.md`, `TMG_stems_analysis.md`, `VISUALISER_refs_analysis.md` | the song, its stems and the references, measured |

Not in the repository: the song and its stems, the feature files made from them, the reference videos and
frames, and everything rendered (`out/`).

## Setup

You need macOS (the export uses the `hevc_videotoolbox` encoder), Python 3.13 and ffmpeg.

```bash
python3.13 -m venv .venv
```

```bash
.venv/bin/pip install -r viz/requirements.txt
```

## The song

In `viz/timeline.toml`, point `[files] song` at the WAV and `[voice] stems` at the vocal stems. Then make the
two feature files the visualizer reads:

```bash
mkdir -p out
```

```bash
.venv/bin/python viz/analyze.py "SONG.wav" viz/features.npz out/overview.png viz/timeline.toml
```

```bash
.venv/bin/python viz/voice.py viz/timeline.toml
```

## Run

The live window plays the song with one look, the one named in `[look] active`:

```bash
.venv/bin/python viz/live.py
```

| Key | Action |
|---|---|
| Space | play / pause (while paused, points keep being added up to the final quality) |
| Left / Right | back / forward 5 s |
| 1-9 | jump to a section |
| V | switch the 16:9 / 9:16 view |
| C | V1's centre flare on / off |
| B | V4's bass layer on / off |
| Esc | quit |

Saving `timeline.toml` or a shader reloads it in the running window.

The section editor plays the whole song as arranged, with a strip under the picture where you say which look
plays where. Every edit is saved at once to `viz/song.toml`, and at launch that file is copied to
`out/arrangements/` with a timestamp. Its keys are listed at the top of `viz/editor.py`.

```bash
.venv/bin/python viz/editor.py
```

## Export

A still or a clip of the active look (`--both` also writes the 9:16 version):

```bash
.venv/bin/python viz/render.py still 60
```

```bash
.venv/bin/python viz/render.py clip 100 130 --both --height 720
```

The whole song as arranged, both orientations, into `out/full/`:

```bash
cd viz && dev/full_song.sh 1080 NAME
```

On a MacBook Neo (A18 Pro, 8 GB) the whole song (4:08, 30 fps) takes 31 minutes at 1080p and 2 hours 6 minutes
at 2160p.

## Tests

```bash
cd viz && ../.venv/bin/python dev/test_arrangement.py
```

It checks the arrangement file, the edit operations, the hand-over windows and the editor against the render
(65 checks). The other scripts in `viz/dev/` are the build's proofs and studies. Many of them read reference
clips and earlier renders that are not in the repository.
