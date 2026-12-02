#!/bin/bash
# Part 1 fix render (arrow on Suresh, bubble timing, stutters smoothed); writes farewell1_new.mp4, then swaps it in.
set -e
PY=~/.video-skill/Scripts/python.exe; W=stories/farewell-v1/work; L=$W/run_fix1.log; J=stories/farewell-v1/farewell1.json
: > $L; step() { echo "== $(date +%H:%M) $*" >> $L; }
outnew() { python - <<'PY'
import json; p="stories/farewell-v1/farewell1.json"; E=json.load(open(p,encoding="utf-8")); E["out"]="4_previews/farewell-v1/farewell1_new.mp4"
json.dump(E,open(p,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
PY
}
step plan
python stories/farewell-v1/make_part1.py >> $L 2>&1; python engine/longform.py $J gfx >> $L 2>&1
$PY stories/farewell-v1/place_gfx.py $J >> $L 2>&1
python stories/farewell-v1/make_part1.py >> $L 2>&1; outnew; python engine/longform.py $J gfx >> $L 2>&1
step "graphics layer"
(cd remotion && rm -rf build-farewell1 && npx remotion bundle src/index.ts --out-dir build-farewell1 --bundle-cache=false --log=error && \
 npx remotion render build-farewell1 Farewell1Gfx "../$W/farewell1/gfx.webm" --codec=vp9 --pixel-format=yuva420p --image-format=png --concurrency=3 --log=error) >> $L 2>&1
step video
CRF=15 python engine/longform.py $J video >> $L 2>&1
rm -f $W/farewell1/v[0-9]*.mp4
step smoothing
$PY engine/deglitch_video.py $J >> $L 2>&1
rm -f $W/farewell1/video_raw.mp4
step sound
python engine/longform.py $J audio >> $L 2>&1; python engine/longform.py $J subs >> $L 2>&1
step final
python engine/longform.py $J final >> $L 2>&1
rm -f $W/farewell1/g[0-9]*.mkv
mv -f 4_previews/farewell-v1/farewell1_new.mp4 4_previews/farewell-v1/farewell1.mp4 2>>$L || echo "SWAP_FAILED (old file open?): new one is farewell1_new.mp4" >> $L
mv -f 4_previews/farewell-v1/farewell1_new.srt 4_previews/farewell-v1/farewell1.srt 2>/dev/null || true
step FINAL_OK
