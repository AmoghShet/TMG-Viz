"""Opens live.py paused at a time, lets it refine, touches timeline.toml and a shader, then closes it.
No audio plays (the window starts paused). usage: phase1_live_smoke.py START"""
import os, subprocess, sys, time
from pathlib import Path
viz = Path(__file__).resolve().parents[1]
p = subprocess.Popen([sys.executable, '-u', 'live.py', '--start', sys.argv[1]], cwd=viz, stdout=subprocess.PIPE,
                     stderr=subprocess.STDOUT, text=True)
time.sleep(4)
for f in (viz / 'timeline.toml', viz / 'shaders' / 'final.frag'):
    os.utime(f)
    time.sleep(2)
p.terminate()
out, _ = p.communicate(timeout=10)
print(out.strip())
print('exit code', p.returncode, '(terminated by this script)' if p.returncode == -15 else '')
