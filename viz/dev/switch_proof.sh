#!/bin/zsh
# V1 on/off proof: switch on (timeline.toml) must equal the C clips, switch off must equal the A clips, frame for frame.
set -e
O=../out/phase2/v1; R=../out/review_tests/haze_2026-12-04; S=$O/switch_proof
sed 's/^centre_flare = true             #/centre_flare = false            #/' timeline.toml > $S/off/settings_off.toml
grep -q '^centre_flare = false            #' $S/off/settings_off.toml
../.venv/bin/python render.py clip 44 54 --both --out ${1:-$O} | tail -2 | head -1
../.venv/bin/python render.py clip 44 54 --both --settings $S/off/settings_off.toml --out $S/off | tail -2 | head -1
md5s() { ffmpeg -v error -i $1 -map 0:v -f framemd5 - | grep -v '^#' | awk -F, '{print $6}' }
for o in 9x16 16x9; do
  on=$(paste -d' ' <(md5s ${1:-$O}/clip_44.000_54.000_1080p_$o.mp4) <(md5s $R/C_haze_with_centre_flare_$o.mp4) | awk '$1==$2' | wc -l | tr -d ' ')
  off=$(paste -d' ' <(md5s $S/off/clip_44.000_54.000_1080p_$o.mp4) <(md5s $R/A_haze_only_$o.mp4) | awk '$1==$2' | wc -l | tr -d ' ')
  echo "$o: switch on = C clip on $on/300 frames; switch off = A clip on $off/300 frames"
done
