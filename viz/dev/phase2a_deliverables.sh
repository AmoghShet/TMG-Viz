#!/bin/zsh
# Regenerates every phase 2a deliverable from the current timeline.toml. Run from viz/.
set -e
PY=../.venv/bin/python
O=../out/phase2/v1
V1=$(ls ~/Downloads/AQP8gx*.mp4)
mkdir -p $O/stills $O/live
for T in 73.5 56 49 84; do $PY render.py still $T --both --out $O/stills | tail -1; done
i=0
for pair in 73.5:f0001 56:f0099 49:f0191 84:f0300; do
  T=${pair%%:*}; R=${pair##*:}; i=$((i+1))
  $PY compare.py side $O/stills/still_$(printf %.3f $T)_1080p_9x16.png $O/ref/frames/$R.jpg $O/stills/side_${i}_t${T}_vs_$R.png \
    --note "9:16 view, ours scaled to the reference size; t=${T}s vs $R" | head -2
done
$PY - <<'PYEOF'
from PIL import Image, ImageDraw
import glob
O='../out/phase2/v1'
ims=[Image.open(p) for p in sorted(glob.glob(f'{O}/stills/side_*.png'))]; w,h=ims[0].size
s=Image.new('RGB',(w*2+10,h*2+10),(40,40,40))
for i,im in enumerate(ims): s.paste(im,((i%2)*(w+10),(i//2)*(h+10)))
s.save(f'{O}/v1_stills_9x16_vs_reference.jpg',quality=92)
g=Image.new('RGB',(1930,1090),(40,40,40))
for i,t in enumerate(('73.500','56.000','49.000','84.000')):
    im=Image.open(f'{O}/stills/still_{t}_1080p_16x9.png').resize((960,540),Image.LANCZOS)
    ImageDraw.Draw(im).text((8,6),f'16:9 master, t={float(t):g}s',fill=(235,235,235)); g.paste(im,((i%2)*970,(i//2)*550))
g.save(f'{O}/v1_stills_16x9.jpg',quality=92)
ref=Image.open('../refs/texture_crops_2x.jpg').crop((0,0,600,600))
ours=Image.open(f'{O}/stills/still_56.000_1080p_9x16.png').resize((720,1280),Image.LANCZOS).crop((60,440,360,740)).resize((600,600),Image.NEAREST)
s=Image.new('RGB',(1210,630),(40,40,40)); s.paste(ours,(0,0)); s.paste(ref,(610,0)); d=ImageDraw.Draw(s)
d.text((6,606),'ours: 9:16 view at the reference size (720x1280), 300x300 crop beside the core, 2x nearest',fill=(235,235,235))
d.text((616,606),'reference: top-left crop of refs/texture_crops_2x.jpg (V1, 2x)',fill=(235,235,235))
s.save(f'{O}/v1_texture_crop_2x.png')
PYEOF
$PY render.py clip 44 54 --both --fps 30 --out $O | tail -3
ffmpeg -v error -y -i $O/clip_44.000_54.000_1080p_30fps_16x9.mp4 -vf "fps=1,scale=384:-1,tile=5x2" -frames:v 1 -q:v 3 $O/clip_44.000_54.000_1080p_30fps_16x9_contact.jpg
ffmpeg -v error -y -i $O/clip_44.000_54.000_1080p_30fps_9x16.mp4 -vf "fps=1,scale=192:-1,tile=10x1" -frames:v 1 -q:v 3 $O/clip_44.000_54.000_1080p_30fps_9x16_contact.jpg
$PY render.py still 56 --both --tier live --out $O/live | tail -1
$PY - <<'PYEOF'
from PIL import Image, ImageDraw
O='../out/phase2/v1'
f=Image.open(f'{O}/stills/still_56.000_1080p_9x16.png'); l=Image.open(f'{O}/live/still_56.000_720p_9x16.png')
W,H=540,960
a=f.resize((W,H),Image.LANCZOS); b=l.resize((W,H),Image.LANCZOS)
ca=f.crop((300,700,620,960)).resize((640,520),Image.NEAREST); cb=l.resize((1080,1920),Image.NEAREST).crop((300,700,620,960)).resize((640,520),Image.NEAREST)
s=Image.new('RGB',(W*2+10+640+10,1050),(40,40,40))
s.paste(b,(0,0)); s.paste(a,(W+10,0)); s.paste(cb,(2*W+20,0)); s.paste(ca,(2*W+20,530))
d=ImageDraw.Draw(s)
for xy,t in [((6,6),'live tier 1280x720, 0.5 pt/px (one pass)'),((W+16,6),'final tier 1920x1080, 2 pt/px'),((2*W+26,6),'live, 2x crop'),((2*W+26,536),'final, 2x crop')]:
    d.rectangle([xy[0]-4,xy[1]-2,xy[0]+7*len(t)+6,xy[1]+14],fill=(0,0,0)); d.text(xy,t,fill=(235,235,235))
s.save(f'{O}/v1_live_vs_final.png')
PYEOF
$PY dev/hatch_sheet.py $O/v1_hatch_strengths.png 56 0.6,1.2,2.4 --crop 330,640,420,300
echo "== scorecard (definitions of viz/dev/ref_metrics.py)"
$PY compare.py score "$V1" $O/clip_44.000_54.000_1080p_30fps_9x16.mp4 $O/clip_44.000_54.000_1080p_30fps_16x9.mp4 $O/stills/still_*_1080p_9x16.png $O/live/still_56.000_720p_9x16.png
echo "== motion (definitions in compare.py: refs/motion_study method)"
$PY compare.py motion "$V1" $O/clip_44.000_54.000_1080p_30fps_9x16.mp4 --out $O/motion_pictures
$PY dev/v1_round.py 23 "final look fix: core is an invisible streak source (no disc), tapering bluish arms, colour zones in the smoke, haze volumes + seam" --times 73.5,56,49,84
echo "== shape_check.py and study.py (refs/motion_study), every frame"
VIZ=$(pwd); S=$VIZ/../out/phase2/v1/study; CLIP=$VIZ/$O/clip_44.000_54.000_1080p_30fps_9x16.mp4
(cd ../refs/motion_study && ../../.venv/bin/python shape_check.py "$CLIP" final_30fps > "$S/final_30fps_shape.txt" 2>&1)
(cd ../refs/motion_study && ../../.venv/bin/python study.py "$CLIP" "$S/final_30fps" --cross 0.5 0.5 --windows 2.0 > "$S/final_30fps.txt" 2>&1)
cat "$S/final_30fps_shape.txt"
$PY dev/frames48_sheet.py "$S/final_30fps/frames_002.00s_x48.jpg" "ours: 48 consecutive frames, 46.0-47.6 s (clip 2.0-3.6 s), 30 fps" \
  ../refs/motion_study/v1/frames_004.10s_x48.jpg "V1: 48 consecutive frames from 4.10 s" $O/v1_48_frames_vs_reference.jpg
echo "== pulse timing at 30 fps"
$PY dev/pulse_timing.py 44 $CLIP
