#!/bin/zsh
# The whole song at 1080p30 on the timeline, rendered per section into out/full/chunks_1080p/ (kept), then joined:
# the chunks' video is concatenated without re-encoding and the song's audio is muxed once over the whole length.
set -e
O=$(pwd)/../out/full; C=$O/chunks_1080p; mkdir -p $C
sed 's/^active = "v1"/active = "timeline"/' timeline.toml > $O/full_song.toml
grep -q '^active = "timeline"' $O/full_song.toml
names=(01_intro_v4 02_a_v1 03_lift_v1 04_noise_burst_v4 05_breakdown_v2 06_climax_v3 07_outro_v4)
bounds=(0 44 87.5 124 127.5 167.5 211.5 248)
for i in {1..7}; do
  A=${bounds[$i]}; B=${bounds[$((i+1))]}; n=${names[$i]}
  if [ -f $C/${n}_16x9.mp4 ] && [ -f $C/${n}_9x16.mp4 ]; then echo "skip $n (done)"; continue; fi
  echo "== $n: $A-$B s  $(date +%H:%M:%S)"
  ../.venv/bin/python render.py clip $A $B --both --tier final --settings $O/full_song.toml --out $C | grep -v "frames, .* ms/frame" | tail -2
  mv $C/clip_$(printf %.3f $A)_$(printf %.3f $B)_1080p_16x9.mp4 $C/${n}_16x9.mp4
  mv $C/clip_$(printf %.3f $A)_$(printf %.3f $B)_1080p_9x16.mp4 $C/${n}_9x16.mp4
done
SONG=$(../.venv/bin/python -c "import tomllib; print(tomllib.load(open('timeline.toml','rb'))['files']['song'])")
for o in 16x9 9x16; do
  : > $C/concat_$o.txt
  for n in $names; do echo "file '$C/${n}_$o.mp4'" >> $C/concat_$o.txt; done
  ffmpeg -v error -y -f concat -safe 0 -i $C/concat_$o.txt -i "$SONG" -map 0:v -map 1:a -c:v copy -c:a alac -t 248 \
    -map_metadata -1 -map_chapters -1 $O/TMG_full_1080p30_$o.mp4
  echo "joined $O/TMG_full_1080p30_$o.mp4"
done
echo "done $(date +%H:%M:%S)"
