#!/bin/zsh
# V4 deliverables: intro 0-20 s at 1080p in both orientations (with sound), studies, final review sheet, V1 re-proof.
set -e
VIZ=$(pwd); O=$VIZ/../out/phase2/v4/final; mkdir -p $O; S=$VIZ/../out/phase2/v4/study
V4=$(ls ~/Downloads/AQOSHh*.mp4)
sed 's/^active = "v1"/active = "v4"/' timeline.toml > $O/settings_v4_active.toml
grep -q '^active = "v4"' $O/settings_v4_active.toml
../.venv/bin/python render.py clip 0 20 --both --settings $O/settings_v4_active.toml --out $O | tail -3
CLIP=$O/clip_0.000_20.000_1080p_9x16.mp4
ffmpeg -v error -y -i $CLIP -vf "fps=1,scale=192:-1,tile=10x2" -frames:v 1 -q:v 3 $O/clip_9x16_contact.jpg
ffmpeg -v error -y -i $O/clip_0.000_20.000_1080p_16x9.mp4 -vf "fps=1,scale=384:-1,tile=5x4" -frames:v 1 -q:v 3 $O/clip_16x9_contact.jpg
../.venv/bin/python dev/three_col_sheet.py "$V4" ../out/phase2/v4/superseded_0426_r09/final/clip_0.000_20.000_1080p_9x16.mp4 $CLIP "final (r10, 1080p)" \
  $O/v4_final_vs_r09_vs_reference.jpg --names "V4 reference,r09 (previous final)" --t0 4.0 --n 15 --f0 120 --r0 288 --f0 306 --r0 309 --f0 528 --r0 142 --f0 551 --r0 620 --run 12
../.venv/bin/python dev/v4_event_study.py $O/settings_v4_active.toml $O/events > $O/events.txt 2>&1
cat $O/events.txt
../.venv/bin/python dev/v4_event_sheet.py $O/events
cd ../refs/motion_study
../../.venv/bin/python study.py $CLIP $S/final --cross 0.5 0.5 --windows 4.0,17.6 > $S/final.txt 2>&1
../../.venv/bin/python coarse_check.py $CLIP final > $S/final_coarse.txt 2>&1
../../.venv/bin/python shape_check.py $CLIP final > $S/final_shape.txt 2>&1
../../.venv/bin/python shape_check.py "$V4" V4 > $S/v4_shape.txt 2>&1
cd $VIZ
echo "== V1 on/off re-proof"
zsh dev/switch_proof.sh ../out/phase2/v4/checks/v1_reproof
