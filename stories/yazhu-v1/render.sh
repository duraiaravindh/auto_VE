#!/usr/bin/env bash
# Render the Yazhu episode (or the sample): audio, graphics layer in 300-frame VP9-alpha chunks (resumable),
# picture, final. Usage: bash stories/yazhu-v1/render.sh   (after python stories/yazhu-v1/make_ep.py [sample])
set -u
cd "/c/Users/durai/OneDrive/Desktop/Personal/AI Video Editor"
J=stories/yazhu-v1/work/yazhu_ep.json
T=stories/yazhu-v1/work/yazhu_ep
export LEAN=1 CRF=20 FCRF=20
mkdir -p 5_exports/yazhu-v1
python engine/longform.py $J audio gfx subs || exit 1
FR=$(python -c "import json;print(json.load(open('remotion/src/yazhu_ep_gfx.json'))['frames'])")
B=/c/Users/durai/AppData/Local/Temp/claude/s/990783519485/scratchpad/bundle
(cd remotion && npx remotion bundle src/index.ts --out-dir $B --log=error > /dev/null 2>&1) || exit 1
rm -rf $T/gparts; mkdir -p $T/gparts; : > $T/gparts/list.txt
for ((a = 0; a < FR; a += 300)); do
  b=$((a + 299)); [ $b -ge $FR ] && b=$((FR - 1))
  p=$T/gparts/g$(printf %05d $a).webm
  echo "file 'g$(printf %05d $a).webm'" >> $T/gparts/list.txt
  ok=0
  for try in 1 2 3; do
    (cd remotion && npx remotion render $B YazhuGfx ../$p.tmp.webm --frames=$a-$b --codec=vp9 --pixel-format=yuva420p --image-format=png --crf=18 --concurrency=6 --timeout=120000 --muted --log=error) && { ok=1; break; }
    rm -f $p.tmp.webm
  done
  [ $ok = 1 ] || { echo "gfx failed at $a"; exit 1; }
  mv $p.tmp.webm $p; echo "gfx $a-$b"
done
ffmpeg -v error -y -f concat -safe 0 -i $T/gparts/list.txt -c copy $T/gfx.webm || exit 1
rm -rf $T/gparts
python engine/longform.py $J video || exit 1
python engine/longform.py $J final || exit 1
echo ALL DONE
