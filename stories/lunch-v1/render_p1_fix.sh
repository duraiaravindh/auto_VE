#!/bin/bash
# Part 1: no emojis, re-timed punch texts and stamps, cleaner subtitles. Graphics render, then the chunked final + checks.
cd "c:/Users/durai/OneDrive/Desktop/Personal/AI Video Editor"
LOG=stories/lunch-v1/work/p1_fix.log
W=stories/lunch-v1/work/lunch_p1
F=4_previews/lunch-v1/koottanchoru-ep1-part1.mp4
echo "start $(date +%T)" > $LOG
rm -f $W/g[0-9][0-9].mkv
OUT_DIR="$(cd $W && pwd -W)"
( cd remotion && rm -rf build-lunch1 && npx remotion bundle src/index.ts --out-dir build-lunch1 --bundle-cache=false --log=error \
  && npx remotion render build-lunch1 LunchGfx1440 "$OUT_DIR/gfx.webm" --codec=vp9 --pixel-format=yuva420p --image-format=png \
     --concurrency=1 --timeout=120000 --log=error ) >> $LOG 2>&1
echo "gfx render exit $? $(date +%T)" >> $LOG
rm -f $F
python engine/longform.py stories/lunch-v1/part1.json final >> $LOG 2>&1; echo "final exit $? $(date +%T)" >> $LOG
ffprobe -v error -count_packets -show_entries stream=codec_type,width,height,nb_read_packets:format=duration,size -of compact $F >> $LOG
ffmpeg -hide_banner -i $F -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tr -s ' ' >> $LOG
df -h /c | tail -1 >> $LOG
echo ALL-DONE >> $LOG
