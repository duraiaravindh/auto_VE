#!/bin/bash
# Full render of one farewell part, low on disk: bash stories/farewell-v1/run_part.sh 2   (log: work/run_p<N>.log)
set -e
N=$1; NAME=farewell$N; PY=~/.video-skill/Scripts/python.exe; W=stories/farewell-v1/work; L=$W/run_p$N.log
: > $L
step() { echo "== $(date +%H:%M) $*" >> $L; }
step plan
python stories/farewell-v1/make_part$N.py >> $L 2>&1
python engine/longform.py stories/farewell-v1/$NAME.json gfx >> $L 2>&1
step "graphics off faces"
$PY stories/farewell-v1/place_gfx.py stories/farewell-v1/$NAME.json >> $L 2>&1
python stories/farewell-v1/make_part$N.py >> $L 2>&1
python engine/longform.py stories/farewell-v1/$NAME.json gfx >> $L 2>&1
step "graphics layer"
(cd remotion && rm -rf build-$NAME && npx remotion bundle src/index.ts --out-dir build-$NAME --bundle-cache=false --log=error && \
 npx remotion render build-$NAME Farewell${N}Gfx "../$W/$NAME/gfx.webm" --codec=vp9 --pixel-format=yuva420p --image-format=png --concurrency=3 --log=error) >> $L 2>&1
step video
CRF=${CRF:-15} python engine/longform.py stories/farewell-v1/$NAME.json video >> $L 2>&1
rm -f $W/$NAME/v[0-9]*.mp4
if [ "${DEGLITCH:-0}" = 1 ]; then $PY engine/deglitch_video.py stories/farewell-v1/$NAME.json >> $L 2>&1; rm -f $W/$NAME/video_raw.mp4; fi
step sound
python engine/longform.py stories/farewell-v1/$NAME.json audio >> $L 2>&1
python engine/longform.py stories/farewell-v1/$NAME.json subs >> $L 2>&1
step final
rm -f 4_previews/farewell-v1/$NAME.mp4  # the older version of this part (replaced here anyway): frees disk for the final chunks
python engine/longform.py stories/farewell-v1/$NAME.json final >> $L 2>&1
rm -f $W/$NAME/g[0-9]*.mkv $W/$NAME/f[0-9]*.mp4
step FINAL_OK
