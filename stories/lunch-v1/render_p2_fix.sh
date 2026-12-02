#!/bin/bash
# Part 2 brought up to Part 1's fixes: no emojis, captions and sounds re-timed to the subtitles, pause-timed subtitles.
# The clips didn't change, so the base cut (work/lunch_p2/video.mp4) is reused.
cd "c:/Users/durai/OneDrive/Desktop/Personal/AI Video Editor"
LOG=stories/lunch-v1/work/p2_fix.log
W=stories/lunch-v1/work/lunch_p2
F=4_previews/lunch-v1/koottanchoru-ep1-part2.mp4
J=stories/lunch-v1/part2.json
echo "start $(date +%T)" > $LOG
python engine/longform.py $J audio gfx subs >> $LOG 2>&1 || { echo "audio/gfx/subs FAILED" >> $LOG; echo ALL-DONE >> $LOG; exit 1; }
echo "audio/gfx/subs ok $(date +%T)" >> $LOG
rm -f $W/g[0-9][0-9].mkv $W/final_c*.mp4
OUT_DIR="$(cd $W && pwd -W)"
( cd remotion && rm -rf build-lunch2 && npx remotion bundle src/index.ts --out-dir build-lunch2 --bundle-cache=false --log=error \
  && npx remotion render build-lunch2 LunchGfx2-1440 "$OUT_DIR/gfx.webm" --codec=vp9 --pixel-format=yuva420p --image-format=png \
     --concurrency=1 --timeout=120000 --log=error ) >> $LOG 2>&1
GX=$?; echo "gfx render exit $GX $(date +%T)" >> $LOG
[ $GX -eq 0 ] || { echo ALL-DONE >> $LOG; exit 1; }
rm -f $F
python engine/longform.py $J final >> $LOG 2>&1; echo "final exit $? $(date +%T)" >> $LOG
ffprobe -v error -count_packets -show_entries stream=codec_type,width,height,nb_read_packets:format=duration,size -of compact $F >> $LOG
ffmpeg -hide_banner -i $F -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tr -s ' ' >> $LOG
df -h /c | tail -1 >> $LOG
echo ALL-DONE >> $LOG
