#!/bin/zsh
# V4 patches for the user: 0-20 s with sound, 1080p, both orientations: r04 (bass layer off) and r04 + bass (on).
set -e
O=../out/patches/v4; mkdir -p $O
for name in v4_r04:false v4_r04_bass:true; do
  n=${name%%:*}; on=${name##*:}
  sed -e 's/^active = "v1"/active = "v4"/' -e "s/^bass_layer = true               #/bass_layer = $on               #/" timeline.toml > $O/$n.toml
  grep -q "^bass_layer = $on " $O/$n.toml
  ../.venv/bin/python render.py clip 0 20 --both --settings $O/$n.toml --out $O | tail -2 | head -1
  mv $O/clip_0.000_20.000_1080p_9x16.mp4 $O/${n}_9x16.mp4
  mv $O/clip_0.000_20.000_1080p_16x9.mp4 $O/${n}_16x9.mp4
done
cp ../out/phase2/v4/rounds/r04_bass_try3/sheet.jpg $O/v4_reference_vs_r04_vs_r04_bass_sheet.jpg
