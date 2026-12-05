#!/bin/bash
# SIM_004 foreground sequential queue. KEEPRAW=1 keeps .raw (caller deletes after extraction). Stops if /home free < 3 GB.
cd "$(dirname "$0")"
for f in "$@"; do
  avail=$(df --output=avail -k /home | tail -1)
  if [ "$avail" -lt 3145728 ]; then echo "$(date +%T) STOP low disk ${avail}k before $f" | tee -a queue.txt; exit 3; fi
  rm -f "$f.log" "$f.raw" "$f.op.raw"
  python3 /home/re3e/RF-Design-Portfolio/tools/ltspice/run_simulation.py "$f.cir" > "$f.runner.txt" 2>&1
  st="OK"; grep -q "Total elapsed" "$f.log" 2>/dev/null || st="FAIL-TO-RUN"
  grep -q "^Measurement:\|^[a-z0-9_]*: " "$f.log" 2>/dev/null || st="$st/no-meas"
  [ "${KEEPRAW:-0}" = 1 ] || rm -f "$f.raw" "$f.op.raw"; rm -f "$f.log.raw"
  echo "$(date +%T) $f $st $(grep -h 'Total elapsed' $f.log 2>/dev/null) $(tail -1 $f.runner.txt)" | tee -a queue.txt
done
