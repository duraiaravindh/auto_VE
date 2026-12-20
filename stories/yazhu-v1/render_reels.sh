#!/usr/bin/env bash
# Render the vertical Reels one after another: plan (make_reels.py), sound, graphics, subtitles, picture, final.
#   bash stories/yazhu-v1/render_reels.sh chatgpt ceo cake ...
set -u
cd "/c/Users/durai/OneDrive/Desktop/Personal/AI Video Editor"
B=/c/Users/durai/AppData/Local/Temp/claude/s/990783519485/scratchpad/bundle_reel
for K in "$@"; do
  J=stories/yazhu-v1/work/reels/$K.json
  T=stories/yazhu-v1/work/reels/$K/yazhu_reel
  echo "== $K $(date +%H:%M)"
  python stories/yazhu-v1/make_reels.py $K | tail -1 || { echo "$K plan failed"; exit 1; }
  python engine/longform.py $J audio gfx subs || { echo "$K audio/gfx/subs failed"; exit 1; }
  # the graphics layer: YazhuReelGfx reads remotion/src/yazhu_reel_gfx.json, so bundle again for every Reel
  (cd remotion && npx remotion bundle src/index.ts --out-dir $B --log=error > /dev/null 2>&1) || { echo "$K bundle failed"; exit 1; }
  N=$(python -c "import json;print(json.load(open('remotion/src/yazhu_reel_gfx.json'))['frames'])")
  (cd remotion && npx remotion render "$B" YazhuReelGfx "../$T/gfx.webm" --frames=0-$((N - 1)) --codec=vp9 --pixel-format=yuva420p \
     --image-format=png --crf=18 --concurrency=6 --timeout=120000 --muted --log=error) || { echo "$K gfx render failed"; exit 1; }
  python engine/longform.py $J video || { echo "$K video failed"; exit 1; }
  python engine/longform.py $J final || { echo "$K final failed"; exit 1; }
  rm -f $T/v*.mp4 $T/v*.sig $T/g*.mkv
  echo "$K done $(date +%H:%M)"
done
echo ALL DONE
