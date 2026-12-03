#!/usr/bin/env python3
"""Create projects/<ID>/ from PROJECT_TEMPLATE. Usage: new_project.py <PROJECT_ID> "<name>" """
import json, shutil, sys
from pathlib import Path
root = Path(__file__).resolve().parent.parent
pid, name = sys.argv[1], sys.argv[2]
dst = root / "projects" / pid
if dst.exists():
    sys.exit(f"{dst} already exists")
shutil.copytree(root / "projects" / "PROJECT_TEMPLATE", dst)
st = dst / "project_state.json"
s = json.loads(st.read_text()); s["project_id"], s["project_name"] = pid, name
st.write_text(json.dumps(s, indent=2) + "\n")
print(dst)
