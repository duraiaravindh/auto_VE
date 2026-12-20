#!/usr/bin/env bash
# Render the tight cut after make_ep.py + `longform.py audio gfx subs`: graphics reused from the full render where
# unchanged (reuse_gfx.py), then picture and final.
set -u
cd "/c/Users/durai/OneDrive/Desktop/Personal/AI Video Editor"
J=stories/yazhu-v1/work/yazhu_ep.json
export LEAN=1 CRF=20 FCRF=20
B=/c/Users/durai/AppData/Local/Temp/claude/s/990783519485/scratchpad/bundle
(cd remotion && npx remotion bundle src/index.ts --out-dir $B --log=error > /dev/null 2>&1) || { echo "bundle failed"; exit 1; }
python stories/yazhu-v1/reuse_gfx.py stories/yazhu-v1/work/old_gfx.json stories/yazhu-v1/work/old_gfx.webm "C:/Users/durai/AppData/Local/Temp/claude/s/990783519485/scratchpad/bundle" || { echo "gfx failed"; exit 1; }
rm -rf stories/yazhu-v1/work/yazhu_ep/gpieces
python engine/longform.py $J video || { echo "video failed"; exit 1; }
python engine/longform.py $J final || { echo "final failed"; exit 1; }
echo ALL DONE
