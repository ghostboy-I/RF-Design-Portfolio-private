#!/usr/bin/env python3
"""Assemble verification/final_engineering_report.md from project artifacts. Usage: generate_report.py projects/<ID>"""
import json, sys, datetime
from pathlib import Path
p = Path(sys.argv[1]); s = json.loads((p / "project_state.json").read_text())
out = [f"# Final Engineering Report — {s['project_name']} ({s['project_id']})",
       f"Revision {s['current_revision']} · generated {datetime.date.today()} · release status: {s['release_status']}", "",
       "## Approval gates", "| Gate | Status |", "|---|---|"] + [f"| {k} | {v} |" for k, v in s["approval_gates"].items()]
out += ["", "## Open issues"] + ([f"- [{i.get('severity','?')}] {i.get('description','')}" for i in s["open_issues"]] or ["- none"])
out += ["", "## Artifacts"]
for f in sorted(x for x in p.rglob("*") if x.is_file() and x.name != ".gitkeep"):
    out.append(f"- `{f.relative_to(p)}`")
for sec, f in [("Design decisions", "design_decisions.md"), ("Revision history", "revision_history.md")]:
    if (p / f).exists(): out += ["", f"## {sec}", (p / f).read_text().split("\n", 1)[-1]]
out += ["", "## Release recommendation", "_Orchestrator to complete. Manufacturing release requires human authorization._"]
dst = p / "verification" / "final_engineering_report.md"; dst.write_text("\n".join(out) + "\n"); print(dst)
