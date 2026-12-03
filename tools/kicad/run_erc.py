#!/usr/bin/env python3
"""Run KiCad ERC. Usage: run_erc.py <file.kicad_sch> <report.json>"""
import subprocess, sys, json
sch, rpt = sys.argv[1], sys.argv[2]
r = subprocess.run(["kicad-cli", "sch", "erc", "--format", "json", "--severity-all", "-o", rpt, sch], capture_output=True, text=True)
print(r.stdout, r.stderr)
v = [x for s in json.load(open(rpt)).get("sheets", []) for x in s.get("violations", [])]
errs = [x for x in v if x.get("severity") == "error"]
print(f"ERC: {len(errs)} errors, {len(v) - len(errs)} warnings -> {rpt}")
sys.exit(1 if errs or r.returncode else 0)
