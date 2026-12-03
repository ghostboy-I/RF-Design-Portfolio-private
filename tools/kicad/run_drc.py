#!/usr/bin/env python3
"""Run KiCad DRC (with schematic parity). Usage: run_drc.py <file.kicad_pcb> <report.json>"""
import subprocess, sys, json
pcb, rpt = sys.argv[1], sys.argv[2]
r = subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "--schematic-parity", "-o", rpt, pcb], capture_output=True, text=True)
print(r.stdout, r.stderr)
d = json.load(open(rpt))
v = d.get("violations", []) + d.get("schematic_parity", [])
errs = [x for x in v if x.get("severity") == "error"]
print(f"DRC: {len(errs)} errors, {len(v) - len(errs)} warnings, {len(d.get('unconnected_items', []))} unconnected -> {rpt}")
sys.exit(1 if errs or d.get("unconnected_items") or r.returncode else 0)
