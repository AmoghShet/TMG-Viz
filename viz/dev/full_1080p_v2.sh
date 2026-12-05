#!/bin/zsh
# Second full file (step 5): re-renders only the breakdown and climax chunks into out/full/chunks_1080p_v2/, then joins
# them with the other five chunks of out/full/chunks_1080p/ into TMG_full_1080p30_{16x9,9x16}_v2.mp4 (audio muxed once).
set -e
O=$(pwd)/../out/full; C1=$O/chunks_1080p; C2=$O/chunks_1080p_v2; mkdir -p $C2
sed 's/^active = "v1"/active = "timeline"/' timeline.toml > $C2/full_song_v2.toml
grep -q '^active = "timeline"' $C2/full_song_v2.toml
for spec in 05_breakdown_v2:127.5:167.5 06_climax_v3:167.5:211.5; do
  n=${spec%%:*}; r=${spec#*:}; A=${r%%:*}; B=${r##*:}
  echo "== $n: $A-$B s  $(date +%H:%M:%S)"
  ../.venv/bin/python render.py clip $A $B --both --tier final --settings $C2/full_song_v2.toml --out $C2 | grep -v "frames, .* ms/frame" | tail -2
  mv $C2/clip_$(printf %.3f $A)_$(printf %.3f $B)_1080p_16x9.mp4 $C2/${n}_16x9.mp4
  mv $C2/clip_$(printf %.3f $A)_$(printf %.3f $B)_1080p_9x16.mp4 $C2/${n}_9x16.mp4
done
SONG=$(../.venv/bin/python -c "import tomllib; print(tomllib.load(open('timeline.toml','rb'))['files']['song'])")
for o in 16x9 9x16; do
  : > $C2/concat_$o.txt
  for n in 01_intro_v4 02_a_v1 03_lift_v1 04_noise_burst_v4; do echo "file '$C1/${n}_$o.mp4'" >> $C2/concat_$o.txt; done
  for n in 05_breakdown_v2 06_climax_v3; do echo "file '$C2/${n}_$o.mp4'" >> $C2/concat_$o.txt; done
  echo "file '$C1/07_outro_v4_$o.mp4'" >> $C2/concat_$o.txt
  ffmpeg -v error -y -f concat -safe 0 -i $C2/concat_$o.txt -i "$SONG" -map 0:v -map 1:a -c:v copy -c:a alac -t 248 \
    -map_metadata -1 -map_chapters -1 $O/TMG_full_1080p30_${o}_v2.mp4
  echo "joined $O/TMG_full_1080p30_${o}_v2.mp4"
done
