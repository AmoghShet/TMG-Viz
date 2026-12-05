#!/bin/zsh
# Renders the active look over START..END in 9:16 and runs refs/motion_study/study.py on it (every frame).
# usage: dev/study_clip.sh START END LABEL [render.py args, e.g. --fps 30 --height 540]
set -e
VIZ=$(pwd)
O=$VIZ/../out/phase2/v1/study
mkdir -p $O
../.venv/bin/python render.py clip $1 $2 --both --out $O "${@:4}" | tail -2 | head -1
CLIP=$(ls -t $O/clip_*9x16.mp4 | head -1)
cd ../refs/motion_study && ../../.venv/bin/python study.py "$CLIP" "$O/$3" --cross 0.5 0.5 > "$O/$3.txt" 2>&1
grep -v "pictures:" "$O/$3.txt"
