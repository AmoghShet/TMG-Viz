#!/bin/zsh
# Renders a short 540p clip of the active look (both orientations) and prints compare.py motion against V1.
# usage: dev/motion_clip.sh START END [extra render.py args]
set -e
O=../out/phase2/v1/motion
mkdir -p $O
../.venv/bin/python render.py clip $1 $2 --both --height 540 --out $O "${@:3}" | tail -2 | head -1
../.venv/bin/python compare.py motion "$(ls ~/Downloads/AQP8gx*.mp4)" $O/clip_$(printf %.3f $1)_$(printf %.3f $2)_540p_9x16.mp4
