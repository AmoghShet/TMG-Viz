"""Settings file for a patch: timeline.toml with LOOK active plus overrides (table.key=value inside looks.LOOK).
usage: patch_settings.py LOOK OUT.toml [table.key=value ...]"""
import re
import sys
import tomllib
from pathlib import Path

look, out = sys.argv[1], Path(sys.argv[2])
s = (Path(__file__).resolve().parents[1] / 'timeline.toml').read_text()
s, n = re.subn(r'^active = "[a-z0-9]+"', f'active = "{look}"', s, count=1, flags=re.M)
assert n == 1
for kv in sys.argv[3:]:
    key, val = kv.split('=', 1)
    tab, k = key.rsplit('.', 1)
    i = s.index(f'[looks.{look}.{tab}]')
    j = s.find('\n[', i + 1)
    j = len(s) if j < 0 else j
    blk, n = re.subn(rf'^{k} = (\{{[^\n]*\}}|\[[^\]]*\]|"[^"]*"|[^ \n]+)', lambda m: f'{k} = {val}', s[i:j], flags=re.M)
    assert n == 1, key
    s = s[:i] + blk + s[j:]
tomllib.loads(s)
out.write_text(s)
