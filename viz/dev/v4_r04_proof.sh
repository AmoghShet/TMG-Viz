#!/bin/zsh
# V4 = r04: renders 0-20 s at 720p (both orientations) from timeline.toml with V4 active (EXTRA overrides, e.g. the bass
# switch off) and compares every decoded frame with out/phase2/v4/rounds/r04.
# usage: dev/v4_r04_proof.sh OUT_DIR [table.key=value ...]
set -e
O=$1; mkdir -p $O; R=../out/phase2/v4/rounds/r04
../.venv/bin/python - $O/settings.toml "${@:2}" <<'PY'
import re, sys, tomllib
from pathlib import Path
s = Path('timeline.toml').read_text()
s, n = re.subn(r'^active = "v1"', 'active = "v4"', s, flags=re.M); assert n == 1
for kv in sys.argv[2:]:
    key, val = kv.split('=', 1)
    tab, k = key.rsplit('.', 1)
    i = s.index(f'[looks.v4.{tab}]'); j = s.find('\n[', i + 1); j = len(s) if j < 0 else j
    blk, n = re.subn(rf'^{k} = (\{{[^\n]*\}}|\[[^\]]*\]|[^ \n]+)', lambda m: f'{k} = {val}', s[i:j], flags=re.M)
    assert n == 1, key
    s = s[:i] + blk + s[j:]
tomllib.loads(s)
Path(sys.argv[1]).write_text(s)
PY
../.venv/bin/python render.py clip 0 20 --both --height 720 --settings $O/settings.toml --out $O | tail -2 | head -1
md5s() { ffmpeg -v error -i $1 -map 0:v -f framemd5 - | grep -v '^#' | awk -F, '{print $6}' }
for o in 9x16 16x9; do
  n=$(paste -d' ' <(md5s $O/clip_0.000_20.000_720p_$o.mp4) <(md5s $R/clip_0.000_20.000_720p_$o.mp4) | awk '$1==$2' | wc -l | tr -d ' ')
  echo "$o: identical to r04 on $n/600 frames"
done
