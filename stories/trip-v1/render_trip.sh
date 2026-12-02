#!/bin/bash
# Vibe with DEE! Vlog 2: base cut, sound, graphics, subtitles, Remotion graphics layer, final, then the check.
cd "c:/Users/durai/OneDrive/Desktop/Personal/AI Video Editor"
LOG=stories/trip-v1/work/render.log
W=stories/trip-v1/work/trip
J=stories/trip-v1/trip.json
F=4_previews/trip-v1/vibe-with-dee-vlog2.mp4
echo "start $(date +%T)" > $LOG
mkdir -p 4_previews/trip-v1
python engine/longform.py $J video audio gfx subs >> $LOG 2>&1 || { echo "steps FAILED" >> $LOG; echo ALL-DONE >> $LOG; exit 1; }
echo "steps ok $(date +%T)" >> $LOG
rm -f $W/g[0-9][0-9].mkv
OUT_DIR="$(cd $W && pwd -W)"
( cd remotion && rm -rf build-trip && npx remotion bundle src/index.ts --out-dir build-trip --bundle-cache=false --log=error \
  && npx remotion render build-trip TripGfx "$OUT_DIR/gfx.webm" --codec=vp9 --pixel-format=yuva420p --image-format=png \
     --concurrency=1 --timeout=120000 --log=error ) >> $LOG 2>&1
GX=$?; echo "gfx render exit $GX $(date +%T)" >> $LOG
[ $GX -eq 0 ] || { echo ALL-DONE >> $LOG; exit 1; }
python engine/longform.py $J final >> $LOG 2>&1; echo "final exit $? $(date +%T)" >> $LOG
grep "^timeline" $LOG | tail -1 >> $LOG
FR=$(grep "^timeline" $LOG | tail -1 | awk '{print $2}')
python engine/check_video.py $F --youtube --frames $FR >> $LOG 2>&1
df -h /c | tail -1 >> $LOG
echo ALL-DONE >> $LOG
