#!/bin/zsh
# One look round: renders START..END (9:16, 30 fps) at HEIGHT and prints shape_check.py + the key study.py lines.
# usage: dev/shape_round.sh START END LABEL HEIGHT [render.py args]
set -e
VIZ=$(pwd); O=$VIZ/../out/phase2/v1/study
mkdir -p $O/rounds
../.venv/bin/python render.py clip $1 $2 --both --fps 30 --height $4 --out $O/rounds "${@:5}" | tail -2 | head -1
CLIP=$O/rounds/clip_$(printf %.3f $1)_$(printf %.3f $2)_$4p_30fps_9x16.mp4
cd ../refs/motion_study
../../.venv/bin/python shape_check.py "$CLIP" "$3" > "$O/rounds/$3_shape.txt" 2>&1
../../.venv/bin/python study.py "$CLIP" "$O/rounds/$3" --cross 0.5 0.5 > "$O/rounds/$3_study.txt" 2>&1
sed -n '2,20p' "$O/rounds/$3_shape.txt"
grep -E "brightness: mean|frame-to-next|still similar|cross arm|core:|arms together|dominant-colour changes|lum +vs" "$O/rounds/$3_study.txt"
