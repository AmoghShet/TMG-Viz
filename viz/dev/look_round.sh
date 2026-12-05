#!/bin/zsh
# One round for any look: timeline.toml with LOOK active plus overrides (table.key=value inside looks.LOOK); renders
# START..END at HEIGHT (both orientations), a three-column sheet (reference | BEST | new) and coarse_check on VIEW.
# usage: dev/look_round.sh LOOK LABEL START END HEIGHT BEST_CLIP|- VIEW(9x16|16x9) "SHEET ARGS" [table.key=value ...]
set -e
LOOK=$1; O=$(pwd)/../out/phase2/$LOOK/rounds/$2; mkdir -p $O
typeset -A REFS; REFS=(v1 AQP8gx v2 AQPuWU v3 AQOCDv v4 AQOSHh)
REF=$(ls ~/Downloads/${REFS[$LOOK]}*.mp4)
../.venv/bin/python - $O/settings.toml $LOOK "${@:9}" <<'PY'
import re, sys, tomllib
from pathlib import Path
s = Path('timeline.toml').read_text()
look = sys.argv[2]
s, n = re.subn(r'^active = "[a-z0-9]+"', f'active = "{look}"', s, count=1, flags=re.M); assert n == 1
for kv in sys.argv[3:]:
    key, val = kv.split('=', 1)
    tab, k = key.rsplit('.', 1)
    i = s.index(f'[looks.{look}.{tab}]'); j = s.find('\n[', i + 1); j = len(s) if j < 0 else j
    blk, n = re.subn(rf'^{k} = (\{{[^\n]*\}}|\[[^\]]*\]|"[^"]*"|[^ \n]+)', lambda m: f'{k} = {val}', s[i:j], flags=re.M)
    assert n == 1, key
    s = s[:i] + blk + s[j:]
tomllib.loads(s)
Path(sys.argv[1]).write_text(s)
PY
../.venv/bin/python render.py clip $3 $4 --both --height $5 --settings $O/settings.toml --out $O | tail -2 | head -1
CLIP=$O/clip_$(printf %.3f $3)_$(printf %.3f $4)_$5p_$7.mp4
BEST=$6; [ "$BEST" = "-" ] && BEST=$CLIP
../.venv/bin/python dev/three_col_sheet.py "$REF" "$BEST" "$CLIP" "$2" $O/sheet.jpg ${=8}
(cd ../refs/motion_study && ../../.venv/bin/python coarse_check.py "$CLIP" "$2" > $O/coarse.txt 2>&1)
cat $O/coarse.txt
