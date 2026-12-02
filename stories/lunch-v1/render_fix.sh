#!/bin/bash
# Redo after the fun round: part 2 final (disk ran out), part 1 audio/gfx/subs (bad sfx path) + final.
cd "c:/Users/durai/OneDrive/Desktop/Personal/AI Video Editor"
LOG=stories/lunch-v1/work/fix_round.log
echo "start $(date +%T)" > $LOG
check() {
  F=$1
  ffprobe -v error -count_packets -show_entries stream=width,height,nb_read_packets:format=duration,size -of compact $F >> $LOG
  ffmpeg -hide_banner -i $F -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tr -s ' ' >> $LOG
  ffmpeg -v error -i $F -an -vf "scale=640:360:flags=area,format=gray" -fps_mode passthrough -f rawvideo - 2>/dev/null | python -c "
import sys,numpy as np
prev=None;n=0;runs=[];run=0
while True:
    b=sys.stdin.buffer.read(640*360)
    if len(b)<640*360: break
    f=np.frombuffer(b,np.uint8).astype(np.int16)
    if prev is not None:
        if np.abs(f-prev).mean()<0.05: run+=1
        else:
            if run>=3: runs.append((round((n-run)/30,1),run))
            run=0
    prev=f;n+=1
print('frames',n,'| frozen stretches:',runs)" >> $LOG
}
echo "== part 2 final" >> $LOG
python engine/longform.py stories/lunch-v1/part2.json final >> $LOG 2>&1; echo "final exit $? $(date +%T)" >> $LOG
check 4_previews/lunch-v1/koottanchoru-ep1-part2.mp4
echo "== part 1" >> $LOG
echo "make done earlier" >> $LOG
W=stories/lunch-v1/work/lunch_p1
python engine/longform.py stories/lunch-v1/part1.json audio gfx subs >> $LOG 2>&1 || { echo "audio/gfx/subs FAILED" >> $LOG; echo ALL-DONE >> $LOG; exit 1; }
echo "audio/gfx/subs ok $(date +%T)" >> $LOG
rm -f $W/g[0-9][0-9].mkv
OUT_DIR="$(cd $W && pwd -W)"
( cd remotion && rm -rf build-lunch1 && npx remotion bundle src/index.ts --out-dir build-lunch1 --bundle-cache=false --log=error \
  && npx remotion render build-lunch1 LunchGfx1440 "$OUT_DIR/gfx.webm" --codec=vp9 --pixel-format=yuva420p --image-format=png \
     --concurrency=1 --timeout=120000 --log=error ) >> $LOG 2>&1
echo "gfx render exit $? $(date +%T)" >> $LOG
python engine/longform.py stories/lunch-v1/part1.json final >> $LOG 2>&1; echo "final exit $? $(date +%T)" >> $LOG
check 4_previews/lunch-v1/koottanchoru-ep1-part1.mp4
df -h /c | tail -1 >> $LOG
echo ALL-DONE >> $LOG
