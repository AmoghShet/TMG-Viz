#!/bin/zsh
# V2 proof (from step 10): 127.5-167.5 s at 1080p, both orientations, from timeline.toml with V2 active, must equal the
# clip the user accepted (out/review_tests/v2_camera_2026-12-04/1_slower_wandering_path_*.mp4) on every decoded frame.
# usage: dev/v2_proof.sh OUT_DIR
set -e
O=$1; R=../out/review_tests/v2_camera_2026-12-04; mkdir -p $O
../.venv/bin/python dev/patch_settings.py v2 $O/settings.toml
../.venv/bin/python render.py clip 127.5 167.5 --both --settings $O/settings.toml --out $O | tail -2 | head -1
md5s() { ffmpeg -v error -i $1 -map 0:v -f framemd5 - | grep -v '^#' | awk -F, '{print $6}' }
for o in 9x16 16x9; do
  n=$(paste -d' ' <(md5s $O/clip_127.500_167.500_1080p_$o.mp4) <(md5s $R/1_slower_wandering_path_$o.mp4) | awk '$1==$2' | wc -l | tr -d ' ')
  echo "$o: identical to the accepted V2 clip on $n/1200 frames"
  [ "$n" = 1200 ]
done
