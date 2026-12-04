#!/bin/bash
# serial job queue (EM_001): each line of the given file = args for a script; logs to logs/
cd "$(dirname "$0")"
while read -r tag script args; do
  [ -z "$tag" ] && continue
  echo "$(date +%T) start $tag" >> logs/queue.log
  MPLBACKEND=Agg ~/opt/openEMS/venv/bin/python $script $args > logs/$tag.log 2>&1
  echo "$(date +%T) done $tag rc=$?" >> logs/queue.log
done < "$1"
