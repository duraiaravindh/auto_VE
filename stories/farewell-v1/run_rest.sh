#!/bin/bash
# After Part 1: check it, free its work files, then render Parts 2 and 3 the same way (log: work/run_rest.log)
W=stories/farewell-v1/work; L=$W/run_rest.log; : > $L
waitfor() { until grep -q -E "FINAL_OK|Traceback" $W/run_p$1.log 2>/dev/null; do sleep 30; done; grep -q FINAL_OK $W/run_p$1.log; }
check() { F=$(grep -o 'timeline [0-9]* frames' $W/run_p$1.log | tail -1 | grep -o '[0-9]*'); echo "== part $1" >> $L
          python engine/check_video.py 4_previews/farewell-v1/farewell$1.mp4 --youtube --frames $F >> $L 2>&1
          rm -f $W/farewell$1/video.mp4 $W/farewell$1/*.wav; df -h . | tail -1 >> $L; }
waitfor 1 || { echo "part 1 failed" >> $L; exit 1; }
check 1
for n in 2 3; do
  bash stories/farewell-v1/run_part.sh $n
  waitfor $n || { echo "part $n failed" >> $L; tail -5 $W/run_p$n.log >> $L; exit 1; }
  check $n
done
echo ALL_DONE >> $L
