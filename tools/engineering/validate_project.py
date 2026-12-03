#!/usr/bin/env python3
"""Check that gate evidence exists and gates are approved in order. Usage: validate_project.py projects/<ID>"""
import json, sys
from pathlib import Path
p = Path(sys.argv[1]); s = json.loads((p / "project_state.json").read_text())
gates = [
    ("requirements", ["requirements/requirements.md"]),
    ("research", ["research/research_report.md"]),
    ("circuit_design", ["circuit_design/schematic_design.md", "circuit_design/component_calculations.md", "circuit_design/component_selection.csv", "circuit_design/simulation_handoff.md"]),
    ("simulation", ["ltspice/simulation_plan.md", "ltspice/simulation_results.md"]),
    ("pcb", ["manufacturing/bom.csv", "manufacturing/fabrication_notes.md"]),
    ("independent_review", ["verification/independent_design_review.md"]),
    ("human_release", ["verification/final_engineering_report.md"]),
]
ok, prev = True, True
rev = s.get("current_revision")
for g, files in gates:
    st = s["approval_gates"].get(g, "pending"); missing = [f for f in files if not (p / f).exists()]
    msg = []
    if st == "approved" and missing: msg.append(f"approved but missing {missing}"); ok = False
    if st == "approved" and not prev: msg.append("approved before an earlier gate"); ok = False
    if g == "simulation" and st == "approved" and (p / files[1]).exists() and f"{rev}" not in (p / files[1]).read_text():
        msg.append(f"results do not mention current revision {rev}"); ok = False
    print(f"{g:20s} {st:10s} {'; '.join(msg) or ('evidence present' if not missing else 'missing: ' + ', '.join(missing))}")
    prev = prev and st == "approved"
crit = [i for i in s.get("open_issues", []) if str(i.get("severity", "")).lower() in ("critical", "major")]
if crit and s["approval_gates"].get("human_release") == "approved": print("open CRITICAL/MAJOR issues with release approved"); ok = False
print("VALID" if ok else "INVALID"); sys.exit(0 if ok else 1)
