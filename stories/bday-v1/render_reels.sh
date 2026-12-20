#!/bin/bash
# Build, render, export and check the story Reels one by one: bash stories/bday-v1/render_reels.sh [id ...]
set -e
# SKIP_BUILD=1 re-renders from the current bday_reels.json (keeps hand fixes to caption timing).
cd "$(dirname "$0")/../.."
IDS=${@:-"kid tidel pindrop tickets footwear kamal raana annamalai"}
mkdir -p 5_exports/bday-v1/reels
n=0
for id in $IDS; do
  if [ -z "$SKIP_BUILD" ]; then python stories/bday-v1/make_reels.py $id; fi
  num=$(python -c "import json; print([d['n'] for d in json.load(open('remotion/src/bday_reels.json',encoding='utf-8')) if d['id']=='$id'][0])")
  frames=$(python -c "import json; print([d['frames'] for d in json.load(open('remotion/src/bday_reels.json',encoding='utf-8')) if d['id']=='$id'][0])")
  raw=4_previews/bday-v1/reel_$id.raw.mp4
  out=5_exports/bday-v1/reels/0${num}_$id.mp4
  (cd remotion && npx remotion render src/index.ts BdayStory-$id ../$raw --log=error --crf=14)
  J=$(ffmpeg -hide_banner -i $raw -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | python -c "import sys,json; t=sys.stdin.read(); d=json.loads(t[t.rindex('{'):t.rindex('}')+1]); print(f\"measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}\")")
  ffmpeg -v error -y -i $raw -vf "scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709:flags=lanczos,format=yuv420p" \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:v libx264 -crf 17 -preset slow \
    -af "loudnorm=I=-14:TP=-1.5:LRA=11:$J:linear=true,aresample=48000" -c:a aac -b:a 256k -movflags +faststart $out
  rm -f $raw
  python engine/check_video.py $out --reel --frames $frames
  echo "DONE $id -> $out"
done
