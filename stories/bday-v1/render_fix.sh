#!/usr/bin/env bash
# After shortening the last talk clip (take 2 ends at 2360.0 s): sound again, the one changed segment, then the final.
cd "/c/Users/durai/OneDrive/Desktop/Personal/AI Video Editor"
export LEAN=1 CRF=20 FCRF=20
J=stories/bday-v1/work/bday_ep.json
T=stories/bday-v1/work/bday_ep
rm -f $T/audio.m4a $T/v112_00.mp4 $T/v112_00.mp4.sig
python engine/longform.py $J audio || exit 1
rm -f stories/bday-v1/work/audio_t1.wav stories/bday-v1/work/audio_t2.wav $T/voice_raw.wav $T/voice.wav $T/mix.wav
ok=0
for try in 1 2 3 4; do
  python engine/longform.py $J video --reuse && { ok=1; break; }
  echo "video retry $try"
done
[ $ok = 1 ] || exit 1
python engine/longform.py $J final || exit 1
echo ALL DONE
