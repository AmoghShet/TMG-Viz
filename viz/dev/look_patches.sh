#!/bin/zsh
# Patches for the user: LOOK active, START..END at 1080p with sound, both orientations, one per NAME (overrides after it).
# usage: dev/look_patches.sh LOOK START END NAME [table.key=value ...]
set -e
O=$(pwd)/../out/patches/$1; mkdir -p $O
../.venv/bin/python - $O/$4.toml $1 "${@:5}" <<'PY'
import re, sys, tomllib
from pathlib import Path
s = Path('timeline.toml').read_text(); look = sys.argv[2]
s, n = re.subn(r'^active = "[a-z0-9]+"', f'active = "{look}"', s, count=1, flags=re.M); assert n == 1
for kv in sys.argv[3:]:
    key, val = kv.split('=', 1); tab, k = key.rsplit('.', 1)
    i = s.index(f'[looks.{look}.{tab}]'); j = s.find('\n[', i + 1); j = len(s) if j < 0 else j
    blk, n = re.subn(rf'^{k} = (\{{[^\n]*\}}|\[[^\]]*\]|"[^"]*"|[^ \n]+)', lambda m: f'{k} = {val}', s[i:j], flags=re.M); assert n == 1, key
    s = s[:i] + blk + s[j:]
tomllib.loads(s); Path(sys.argv[1]).write_text(s)
PY
../.venv/bin/python render.py clip $2 $3 --both --settings $O/$4.toml --out $O | tail -2 | head -1
mv $O/clip_$(printf %.3f $2)_$(printf %.3f $3)_1080p_9x16.mp4 $O/$4_9x16.mp4
mv $O/clip_$(printf %.3f $2)_$(printf %.3f $3)_1080p_16x9.mp4 $O/$4_16x9.mp4
