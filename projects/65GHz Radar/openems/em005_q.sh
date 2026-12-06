#!/bin/bash
# EM_005 serial queue: sim dirs + outputs under simscratch/EM_005 (--keep 0); stops if /home < 3 GB free.
S=/home/re3e/RF-Design-Portfolio/simscratch/EM_005
cd "/home/re3e/RF-Design-Portfolio/projects/65GHz Radar/openems"
while read -r tag args; do
  [ -z "$tag" ] && continue; [[ "$tag" == \#* ]] && continue
  av=$(df --output=avail -k /home | tail -1)
  if [ "$av" -lt 3145728 ]; then echo "$(date +%T) STOP low disk ${av}k before $tag" >> $S/logs/queue.log; exit 3; fi
  echo "$(date +%T) start $tag (avail ${av}k)" >> $S/logs/queue.log
  EM_OUT=$S MPLBACKEND=Agg ~/opt/openEMS/venv/bin/python em005_feed.py $args > $S/logs/$tag.log 2>&1
  echo "$(date +%T) done $tag rc=$?" >> $S/logs/queue.log
done < "$1"
