#!/bin/bash
# Vlog 2, round 2: new field and sunset shots, tag and stamp fixes, then phone-stutter smoothing before the final.
cd "c:/Users/durai/OneDrive/Desktop/Personal/AI Video Editor"
LOG=stories/trip-v1/work/render4.log
W=stories/trip-v1/work/trip
J=stories/trip-v1/trip.json
F=4_previews/trip-v1/vibe-with-dee-vlog2.mp4
echo "start $(date +%T)" > $LOG
rm -f $W/video_raw.mp4
python engine/longform.py $J video audio gfx subs --reuse >> $LOG 2>&1 || { echo "steps FAILED" >> $LOG; echo ALL-DONE >> $LOG; exit 1; }
echo "steps ok $(date +%T)" >> $LOG
rm -f $W/g[0-9][0-9].mkv
OUT_DIR="$(cd $W && pwd -W)"
( cd remotion && rm -rf build-trip && npx remotion bundle src/index.ts --out-dir build-trip --bundle-cache=false --log=error \
  && npx remotion render build-trip TripGfx "$OUT_DIR/gfx.webm" --codec=vp9 --pixel-format=yuva420p --image-format=png \
     --concurrency=1 --timeout=120000 --log=error ) >> $LOG 2>&1
GX=$?; echo "gfx render exit $GX $(date +%T)" >> $LOG
[ $GX -eq 0 ] || { echo ALL-DONE >> $LOG; exit 1; }
"$HOME/.video-skill/Scripts/python.exe" engine/deglitch_video.py $J >> $LOG 2>&1 || { echo "deglitch FAILED" >> $LOG; echo ALL-DONE >> $LOG; exit 1; }
echo "deglitch ok $(date +%T)" >> $LOG
python engine/longform.py $J final >> $LOG 2>&1; echo "final exit $? $(date +%T)" >> $LOG
FR=$(grep "^timeline" $LOG | tail -1 | awk '{print $2}')
python engine/check_video.py $F --youtube --frames $FR >> $LOG 2>&1
df -h /c | tail -1 >> $LOG
echo ALL-DONE >> $LOG
