#!/bin/bash
# strictly sequential driver: one gen11 set after the other, one LTspice process at a time (chunk.py -> one.py)
cd /home/re3e/RF-Design-Portfolio/simscratch/sim009
for s in "$@"; do python3 chunk.py $s 999; done
echo ALLDONE
