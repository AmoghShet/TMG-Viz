#!/bin/zsh
# One centre-flare try: settings = viz/timeline.toml with the given drive.centre_* values; renders 44-54 at 1080p (both
# orientations) and prints the near-white line of shape_check.py and coarse_check.py's summary.
# usage: dev/c_try.sh LABEL key=value [key=value ...]   (keys inside [looks.v1.drive])
set -e
VIZ=$(pwd); O=$VIZ/../out/review_tests/haze_2026-12-04/C_check/$1; mkdir -p $O
../.venv/bin/python - $O/settings.toml "${@:2}" <<'PY'
import re, sys
from pathlib import Path
s = Path('timeline.toml').read_text()
i = s.index('[looks.v1.drive]'); j = s.index('[looks.v1.pulse]')
d = s[i:j]
for kv in sys.argv[2:]:
    k, v = kv.split('=')
    d, n = re.subn(rf'^{k} = (\[[^\]]*\]|[^ ]+)', f'{k} = {v}', d, flags=re.M)
    assert n == 1, k
Path(sys.argv[1]).write_text(s[:i] + d + s[j:])
PY
../.venv/bin/python render.py clip 44 54 --both --settings $O/settings.toml --out $O | tail -2 | head -1
cd ../refs/motion_study
../../.venv/bin/python shape_check.py $O/clip_44.000_54.000_1080p_9x16.mp4 $1 > $O/shape.txt 2>&1
../../.venv/bin/python coarse_check.py $O/clip_44.000_54.000_1080p_9x16.mp4 $1 > $O/coarse.txt 2>&1
grep "near-white" $O/shape.txt; cat $O/coarse.txt
