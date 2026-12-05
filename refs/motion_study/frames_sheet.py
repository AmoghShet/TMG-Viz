import subprocess, sys, numpy as np
from PIL import Image, ImageDraw
video, start, count, step, cols, tw, out = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
p = subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',video],capture_output=True,text=True).stdout.strip().split(',')
w, h = int(p[0]), int(p[1]); th = int(round(tw*h/w/2))*2
n = count*step
raw = subprocess.run(['ffmpeg','-v','error','-ss',str(start),'-i',video,'-frames:v',str(n),'-vf',f'scale={tw}:{th}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, th, tw, 3)[::step]
rows = (len(fr)+cols-1)//cols
sheet = Image.new('RGB', (cols*tw, rows*th))
d = ImageDraw.Draw(sheet)
for i, f in enumerate(fr):
    x, y = (i%cols)*tw, (i//cols)*th
    sheet.paste(Image.fromarray(f), (x, y))
    d.text((x+3, y+2), f'{start + i*step/30:.2f}', fill=(255,255,0))
sheet.save(out, quality=88)
print(out, len(fr), sheet.size)
