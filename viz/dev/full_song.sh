#!/bin/zsh
# The whole song on the timeline: settings = timeline.toml with [look] active = "timeline", 0-248 s, both orientations.
# usage: dev/full_song.sh HEIGHT NAME   ->  out/full/NAME_{16x9,9x16}.mp4
set -e
O=$(pwd)/../out/full; mkdir -p $O
sed 's/^active = "v1"/active = "timeline"/' timeline.toml > $O/full_song.toml
grep -q '^active = "timeline"' $O/full_song.toml
../.venv/bin/python render.py clip 0 248 --both --tier final --height $1 --settings $O/full_song.toml --out $O | grep -v "frames, .* ms/frame" | tail -4
mv $O/clip_0.000_248.000_$1p_16x9.mp4 $O/$2_16x9.mp4
mv $O/clip_0.000_248.000_$1p_9x16.mp4 $O/$2_9x16.mp4
ls -la $O/$2_16x9.mp4 $O/$2_9x16.mp4
