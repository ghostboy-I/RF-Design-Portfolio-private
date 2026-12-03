#!/usr/bin/env python3
"""Export BOM, Gerbers and drill files. Usage: export_bom.py <file.kicad_sch> <file.kicad_pcb> <manufacturing_dir>"""
import subprocess, sys
from pathlib import Path
sch, pcb, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
(out / "gerbers").mkdir(parents=True, exist_ok=True); (out / "drill_files").mkdir(parents=True, exist_ok=True)
cmds = [
    ["kicad-cli", "sch", "export", "bom", "--fields", "Reference,Value,Footprint,Manufacturer,MPN,${QUANTITY}", "--group-by", "Value,Footprint,MPN", "-o", str(out / "bom.csv"), sch],
    ["kicad-cli", "pcb", "export", "gerbers", "-o", str(out / "gerbers"), pcb],
    ["kicad-cli", "pcb", "export", "drill", "-o", str(out / "drill_files") + "/", pcb],
    ["kicad-cli", "pcb", "export", "pos", "--format", "csv", "--units", "mm", "-o", str(out / "positions.csv"), pcb],
]
rc = 0
for c in cmds:
    r = subprocess.run(c, capture_output=True, text=True); rc |= r.returncode
    print(("OK  " if r.returncode == 0 else "FAIL") + " " + " ".join(c[1:4]), r.stderr.strip()[-300:])
sys.exit(rc)
