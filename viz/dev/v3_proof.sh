#!/bin/zsh
# V3 proof (from step 9): 167.5-187.5 s at 720p, both orientations, from timeline.toml with V3 active, must equal the clip
# the user chose (out/review_tests/v3_speed_2026-12-04/1_original_speed_no_shifts_*.mp4) on every decoded frame.
# usage: dev/v3_proof.sh OUT_DIR
set -e
O=$1; R=../out/review_tests/v3_speed_2026-12-04; mkdir -p $O
../.venv/bin/python dev/patch_settings.py v3 $O/settings.toml
../.venv/bin/python render.py clip 167.5 187.5 --both --height 720 --settings $O/settings.toml --out $O | tail -2 | head -1
md5s() { ffmpeg -v error -i $1 -map 0:v -f framemd5 - | grep -v '^#' | awk -F, '{print $6}' }
for o in 9x16 16x9; do
  n=$(paste -d' ' <(md5s $O/clip_167.500_187.500_720p_$o.mp4) <(md5s $R/1_original_speed_no_shifts_$o.mp4) | awk '$1==$2' | wc -l | tr -d ' ')
  echo "$o: identical to the chosen V3 clip on $n/600 frames"
  [ "$n" = 600 ]
done
