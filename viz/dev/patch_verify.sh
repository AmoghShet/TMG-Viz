#!/bin/zsh
# Regenerates a patch's settings from the current timeline.toml and proves it reproduces the existing clip: renders
# into out/patches/checks/NAME and compares every decoded frame of both orientations.
# usage: dev/patch_verify.sh LOOK START END NAME [table.key=value ...]
set -e
P=$(pwd)/../out/patches/$1; K=$(pwd)/../out/patches/checks/$4; mkdir -p $K
../.venv/bin/python dev/patch_settings.py $1 $P/$4.toml "${@:5}"
../.venv/bin/python render.py clip $2 $3 --both --settings $P/$4.toml --out $K | tail -2 | head -1
md5s() { ffmpeg -v error -i $1 -map 0:v -f framemd5 - | grep -v '^#' | awk -F, '{print $6}' }
for o in 9x16 16x9; do
  new=$K/clip_$(printf %.3f $2)_$(printf %.3f $3)_1080p_$o.mp4
  n=$(paste -d' ' <(md5s $new) <(md5s $P/$4_$o.mp4) | awk '$1==$2' | wc -l | tr -d ' ')
  t=$(md5s $P/$4_$o.mp4 | wc -l | tr -d ' ')
  echo "$4 $o: regenerated settings reproduce the clip on $n/$t frames"
done
