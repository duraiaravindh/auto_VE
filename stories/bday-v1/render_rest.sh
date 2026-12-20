#!/usr/bin/env bash
# Resume: picture segments (finished ones are kept with --reuse; retried after a low-memory crash), then the final.
cd "/c/Users/durai/OneDrive/Desktop/Personal/AI Video Editor"
export LEAN=1 CRF=20 FCRF=20
J=stories/bday-v1/work/bday_ep.json
ok=0
for try in 1 2 3 4 5 6; do
  python engine/longform.py $J video --reuse && { ok=1; break; }
  echo "video retry $try"
done
[ $ok = 1 ] || exit 1
python engine/longform.py $J final || exit 1
echo ALL DONE
