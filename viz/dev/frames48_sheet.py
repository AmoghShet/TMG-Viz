"""Ours beside V1: two study.py 48-consecutive-frame sheets side by side, scaled to the same height.
usage: frames48_sheet.py OURS.jpg OURS_LABEL V1.jpg V1_LABEL OUT.jpg"""
import sys
from PIL import Image, ImageDraw

ours, ours_label, ref, ref_label, out = sys.argv[1:6]
a, b = Image.open(ours), Image.open(ref)
h = min(a.height, b.height)
a = a.resize((round(a.width * h / a.height), h), Image.LANCZOS)
b = b.resize((round(b.width * h / b.height), h), Image.LANCZOS)
s = Image.new('RGB', (a.width + b.width + 20, h + 30), (40, 40, 40))
s.paste(a, (0, 30))
s.paste(b, (a.width + 20, 30))
d = ImageDraw.Draw(s)
d.text((6, 8), ours_label, fill=(235, 235, 235))
d.text((a.width + 26, 8), ref_label, fill=(235, 235, 235))
s.save(out, quality=92)
print(out)
