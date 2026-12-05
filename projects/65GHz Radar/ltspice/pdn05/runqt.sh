#!/bin/bash
# SIM_003: sequential LTspice queue run in tmpfs (the /home disk is full); .log/.runner.txt copied back, .raw kept only for KEEP_RAW names (copied back)
H="$(cd "$(dirname "$0")" && pwd)"; T=/tmp/claude-1000/s/805633669552/scratchpad/ltrun; mkdir -p "$T"
for f in "$@"; do
  cp "$H/$f.cir" "$T/"; rm -f "$T/$f.log" "$T/$f.raw"
  python3 /home/re3e/RF-Design-Portfolio/tools/ltspice/run_simulation.py "$T/$f.cir" > "$H/$f.runner.txt" 2>&1
  cp "$T/$f.log" "$H/$f.log" 2>/dev/null
  echo "$(date +%T) $f $(tail -1 $H/$f.runner.txt)" >> "$H/queue.txt"
  case " $KEEP_RAW " in *" $f "*) ;; *) rm -f "$T/$f.raw" "$T/$f.op.raw";; esac
done
echo "QUEUE DONE $(date +%T) n=$#" >> "$H/queue.txt"
