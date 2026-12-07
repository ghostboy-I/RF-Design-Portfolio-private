#!/bin/bash
# PCB_002 build: footprints -> schematic -> netlist check -> board -> project rules/stack-up -> DRC
set -e
cd "$(dirname "$0")"
python3 footprints.py > /dev/null
python3 gen_sch.py
python3 check_netlist.py
python3 gen_pcb.py
python3 setup_project.py
cd ../pcb
for pass in 1 2 3; do
  kicad-cli pcb drc --format json --severity-all -o ../reports/drc_pre_route.json radar65.kicad_pcb > /dev/null 2>&1
  python3 ../scripts/autoroute.py ../reports/drc_pre_route.json 2>&1 | grep -v Debug
done
