#!/usr/bin/env bash
# Sound-only update (whistles removed): new audio.m4a, then swap it into the exported file (picture copied as is).
cd "/c/Users/durai/OneDrive/Desktop/Personal/AI Video Editor"
export LEAN=1
J=stories/bday-v1/work/bday_ep.json
T=stories/bday-v1/work/bday_ep
O=5_exports/bday-v1/happy_birthday_rajinikanth_sir.mp4
rm -f $T/audio.m4a
python engine/longform.py $J audio || exit 1
rm -f stories/bday-v1/work/audio_t1.wav stories/bday-v1/work/audio_t2.wav $T/voice_raw.wav $T/voice.wav $T/mix.wav
ffmpeg -v error -y -i $O -i $T/audio.m4a -map 0:v -map 1:a -c copy -movflags +faststart ${O%.mp4}_new.mp4 || exit 1
mv -f ${O%.mp4}_new.mp4 $O
echo ALL DONE
