#!/bin/bash
# Re-cut the intro in HD colour, re-join, final assembly, then the checks (frames, freezes, loudness, timing).
cd "c:/Users/durai/OneDrive/Desktop/Personal/AI Video Editor"
LOG=stories/lunch-v1/work/final_p1c.log
F=4_previews/lunch-v1/koottanchoru-ep1-part1.mp4
echo "start $(date +%T)" > $LOG
python engine/longform.py stories/lunch-v1/part1.json video --reuse >> $LOG 2>&1; echo "video exit $? $(date +%T)" >> $LOG
ffprobe -v error -select_streams v:0 -show_entries stream=color_space,color_transfer -of csv=p=0 stories/lunch-v1/work/lunch_p1/v004.mp4 >> $LOG
python engine/longform.py stories/lunch-v1/part1.json final >> $LOG 2>&1; echo "final exit $? $(date +%T)" >> $LOG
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
echo ALL-DONE >> $LOG
