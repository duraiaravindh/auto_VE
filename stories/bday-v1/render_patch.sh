#!/usr/bin/env bash
# Fix for repeated clip ids (graphics/sounds of chapters 2-3 had landed in chapters 13 and 15): new sound, then only the
# four picture chunks that change (minutes 4, 6, 35, 45) spliced into the exported file.
cd "/c/Users/durai/OneDrive/Desktop/Personal/AI Video Editor"
export LEAN=1 CRF=20 FCRF=20
J=stories/bday-v1/work/bday_ep.json
T=stories/bday-v1/work/bday_ep
rm -f $T/audio.m4a
python engine/longform.py $J audio || exit 1
rm -f stories/bday-v1/work/audio_t1.wav stories/bday-v1/work/audio_t2.wav $T/voice_raw.wav $T/voice.wav $T/mix.wav
python stories/bday-v1/patch_chunks.py $J 4,6,35,45 || exit 1
echo ALL DONE
