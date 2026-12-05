#!/bin/bash
cd "$(dirname "$0")"
for f in $(cat queue_lg10.txt queue_lg1.txt); do
  KEEPRAW=1 ./runq.sh $f || exit 3
  [ -f $f.raw ] && python3 lganal.py $f.raw > $f.lg.txt 2>&1; rm -f $f.raw
done
./runq.sh $(cat queue_s5fix.txt) $(cat queue_mc8_i.txt) $(cat queue_fac8_i.txt) $(cat queue_mc8_ii.txt) $(cat queue_fac8_ii.txt)
echo ALLDONE
