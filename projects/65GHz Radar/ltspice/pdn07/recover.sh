#!/bin/bash
# raw extraction for hung load-step runs (chirps 0.5 ms): stim (i) 0.45-1.0 ms, stim (ii) 2.45-3.0 ms
cd "$(dirname "$0")"
for r in $(ls *.hung[0-9]*.raw 2>/dev/null); do
  n=${r%%.hung*}; [ -f $n.hung.rawmeas.json ] && { rm -f $r; continue; }
  cp $n.log $n.hung.log; mv $r $n.hung.raw
  case $n in *_ii_*) a=2.45e-3; b=3.0e-3;; *) a=0.45e-3; b=1.0e-3;; esac
  python3 rawmeas.py $n.hung.raw $a $b && rm -f $n.hung.raw
done
