"""Every visible V4 flare (and the burst) as 6 consecutive frames from the pulse frame - 1, from the events study.
usage: v4_event_sheet.py EVENTS_DIR"""
import json
import subprocess
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ev = Path(sys.argv[1])
rows = [r for r in json.load(open(ev / 'events.json')) if 'off' in r and (r['chosen'] or r['burst'])]
rows.sort(key=lambda r: -r['light'])
W, H = 135, 240
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(ev / 'on.mp4'), '-vf', f'scale={W}:{H}:flags=area', '-f', 'rawvideo',
                      '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
cols = 2
per = 6 * (W + 2) + 10
sheet = Image.new('RGB', (cols * per, ((len(rows) + cols - 1) // cols) * (H + 16)), (20, 20, 20))
d = ImageDraw.Draw(sheet)
for i, r in enumerate(rows):
    x0, y0 = (i % cols) * per, (i // cols) * (H + 16)
    d.text((x0 + 2, y0 + 2), f"{'BURST ' if r['burst'] else ''}{r['t']:.2f}s light {r['light'] * 1e3:.1f} off {r['off']:.2f}w", fill=(255, 220, 120))
    for j in range(6):
        k = min(max(r['frame'] - 1 + j, 0), len(F) - 1)
        sheet.paste(Image.fromarray(F[k]), (x0 + j * (W + 2), y0 + 16))
sheet.save(ev / 'every_event_6_consecutive_frames.jpg', quality=88)
print(ev / 'every_event_6_consecutive_frames.jpg', len(rows))
