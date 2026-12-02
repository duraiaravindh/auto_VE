#!/bin/bash
# Part 1: graphics layer at 1440p, then the final assembly. The cuts from the 4K original and the sound are already
# built (video --reuse keeps every finished segment), so only missing pieces are redone.
cd "c:/Users/durai/OneDrive/Desktop/Personal/AI Video Editor"
LOG=stories/lunch-v1/work/part1_render.log
echo "start $(date +%T)" > "$LOG"
OUT_DIR="$(cd stories/lunch-v1/work/lunch_p1 && pwd -W)"
( cd remotion && rm -rf build-lunch && npx remotion bundle src/index.ts --out-dir build-lunch --bundle-cache=false --log=error \
  && npx remotion render build-lunch LunchGfx1440 "$OUT_DIR/gfx.webm" --codec=vp9 --pixel-format=yuva420p --image-format=png \
     --concurrency=1 --timeout=120000 --log=error ) >> "$LOG" 2>&1
echo "gfx exit $? $(date +%T)" >> "$LOG"
python engine/longform.py stories/lunch-v1/part1.json video --reuse >> "$LOG" 2>&1
echo "video check exit $? $(date +%T)" >> "$LOG"
python engine/longform.py stories/lunch-v1/part1.json final >> "$LOG" 2>&1
echo "final exit $? $(date +%T)" >> "$LOG"
ffprobe -v error -show_entries stream=width,height,nb_frames:format=duration,size -of compact 4_previews/lunch-v1/koottanchoru-ep1-part1.mp4 >> "$LOG" 2>&1
echo ALL-DONE >> "$LOG"
