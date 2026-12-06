#!/bin/bash
# process finished ripple raws: rawfft (Table 7-2 lines, 4 rails) + rip12 (1V2/3V3/VB2), then delete the raw
cd "$(dirname "$0")"
for r in S2_ripple*_SIM005.raw S3_ripple*_SIM005.raw S6_ripple*_SIM005.raw S7rip*_SIM005.raw; do
  [ -f "$r" ] || continue; n=${r%.raw}; grep -q "Total elapsed" $n.log || continue
  python3 rawfft.py $r --json $n.fft.json --png $n.png > $n.fft.txt 2>&1; python3 rip12.py $r > $n.rip12.txt 2>&1; rm -f $r; echo "== $n"; cat $n.fft.txt $n.rip12.txt
done
