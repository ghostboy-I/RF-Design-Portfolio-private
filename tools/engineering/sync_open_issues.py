#!/usr/bin/env python3
"""Regenerate the Obsidian 'Open Issues' note from project_state.json.

The repo is the source of record; this note is a generated view of it, so the two
cannot drift. Dated narrative goes in the separate '<ID> - Open Issues Log' note.

Usage: python3 tools/engineering/sync_open_issues.py projects/<ID>
"""
import json
import sys
from datetime import date
from pathlib import Path

proj = Path(sys.argv[1]).resolve()
pid = proj.name
state = json.loads((proj / "project_state.json").read_text())
vault = Path.home() / "Documents/Notes/RF Engineering/Projects" / pid
order = {"critical": 0, "major": 1, "minor": 2, "info": 3}

open_rows, closed_rows = [], []
for i in sorted(state["open_issues"], key=lambda i: order.get(i["severity"], 9)):
    desc = i["description"].replace("|", "/").replace("\n", " ")
    row = f"| {i['id']} | {i['severity']} | {desc} | {i.get('owner', '')} |"
    (closed_rows if i.get("status") == "resolved" else open_rows).append(row)

gates = " · ".join(f"{k}: **{v}**" for k, v in state["approval_gates"].items())
hdr = "| ID | Severity | Issue | Owner |\n|---|---|---|---|"
out = f"""---
tags: [rf, rf/project, radar, issues]
---
# {pid}: Open Issues
Back to [[{pid}]]. **Generated** from `project_state.json` by `tools/engineering/sync_open_issues.py` on {date.today()}; do not hand-edit (edit the JSON, then re-run). History: [[{pid} - Open Issues Log]].

Revision **{state['current_revision']}**, stage **{state['current_stage']}**.
Gates: {gates}

## Open ({len(open_rows)})
{hdr}
{chr(10).join(open_rows)}
"""
if closed_rows:
    out += f"\n## Resolved, kept for traceability ({len(closed_rows)})\n{hdr}\n" + "\n".join(closed_rows) + "\n"
(vault / f"{pid} - Open Issues.md").write_text(out)
print(f"wrote {len(open_rows)} open, {len(closed_rows)} resolved")
