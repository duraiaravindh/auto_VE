#!/bin/bash
# 2026-11-24 round: more comic music (louder), more sounds and fun graphics, a bloopers segment in each part.
# Per part: new shots only (--reuse), the sound mix, the graphics layer, subtitles, final assembly, then the checks.
cd "c:/Users/durai/OneDrive/Desktop/Personal/AI Video Editor"
LOG=stories/lunch-v1/work/fun_round.log
echo "start $(date +%T)" > $LOG
for P in 1 2; do
  J=stories/lunch-v1/part$P.json
  W=stories/lunch-v1/work/lunch_p$P
  F=4_previews/lunch-v1/koottanchoru-ep1-part$P.mp4
  COMP=$([ $P = 1 ] && echo LunchGfx1440 || echo LunchGfx2-1440)
  echo "== part $P" >> $LOG
  rm -f $W/video.mp4  # rebuilt from the shots; frees space first
  python engine/longform.py $J video --reuse >> $LOG 2>&1; echo "video exit $? $(date +%T)" >> $LOG
  python engine/longform.py $J audio gfx subs >> $LOG 2>&1; echo "audio/gfx/subs exit $? $(date +%T)" >> $LOG
  rm -f $W/g[0-9][0-9].mkv  # graphic pieces are reused by frame count only
  OUT_DIR="$(cd $W && pwd -W)"
  ( cd remotion && rm -rf build-lunch$P && npx remotion bundle src/index.ts --out-dir build-lunch$P --bundle-cache=false --log=error \
    && npx remotion render build-lunch$P $COMP "$OUT_DIR/gfx.webm" --codec=vp9 --pixel-format=yuva420p --image-format=png \
       --concurrency=1 --timeout=120000 --log=error ) >> $LOG 2>&1
  echo "gfx render exit $? $(date +%T)" >> $LOG
  python engine/longform.py $J final >> $LOG 2>&1; echo "final exit $? $(date +%T)" >> $LOG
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
done
echo ALL-DONE >> $LOG
