#!/bin/zsh
# One V4 round: settings = timeline.toml with the V4 look active plus overrides (table.key=value inside looks.v4);
# renders the intro 0-20 s (both orientations) at HEIGHT, the review sheet against V4 and BEST, and coarse_check.
# usage: dev/v4_round.sh LABEL HEIGHT BEST_CLIP_9x16|- [table.key=value ...]
set -e
VIZ=$(pwd); O=$VIZ/../out/phase2/v4/rounds/$1; mkdir -p $O
V4=$(ls ~/Downloads/AQOSHh*.mp4)
../.venv/bin/python - $O/settings.toml "${@:4}" <<'PY'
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
../.venv/bin/python render.py clip 0 20 --both --height $2 --settings $O/settings.toml --out $O | tail -2 | head -1
CLIP=$O/clip_0.000_20.000_$2p_9x16.mp4
BEST=$3; [ "$BEST" = "-" ] && BEST=$CLIP
../.venv/bin/python dev/three_col_sheet.py "$V4" "$BEST" "$CLIP" "$1" $O/sheet.jpg --names "V4 reference,best earlier" \
  --t0 4.0 --n 15 --f0 120 --r0 288 --f0 306 --r0 309 --run 12
(cd ../refs/motion_study && ../../.venv/bin/python coarse_check.py "$CLIP" "$1" > $O/coarse.txt 2>&1)
cat $O/coarse.txt
