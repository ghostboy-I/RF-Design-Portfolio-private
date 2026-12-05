#!/bin/bash
# EM_004 serial queue: outputs to tmpfs ($S) because /home is full
S=/tmp/claude-1000/s/805633669552/scratchpad/em
cd "/home/re3e/RF-Design-Portfolio/projects/65GHz Radar/openems"
while read -r tag script args; do
  [ -z "$tag" ] && continue
  echo "$(date +%T) start $tag" >> $S/logs/queue.log
  EM_OUT=$S MPLBACKEND=Agg ~/opt/openEMS/venv/bin/python $script $args > $S/logs/$tag.log 2>&1
  echo "$(date +%T) done $tag rc=$?" >> $S/logs/queue.log
done < "$1"
