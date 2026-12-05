#!/bin/bash
# sequential LTspice queue (muvm cannot run concurrent instances reliably)
cd "$(dirname "$0")"
for f in "$@"; do
  rm -f "$f.log" "$f.raw"
  python3 /home/re3e/RF-Design-Portfolio/tools/ltspice/run_simulation.py "$f.cir" > "$f.runner.txt" 2>&1
  echo "$(date +%T) $f $(tail -1 $f.runner.txt)" >> queue.txt
done
echo "QUEUE DONE $*" >> queue.txt
