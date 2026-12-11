"""PCB_004 step 0: KiCad 10 requires units in .kicad_dru numbers. Without them the DRC engine fails to parse
the file ("Missing units for '0.5'") and kicad-cli silently runs DRC with NO custom rules. That is the real cause of
the PCB_003 "escape rule priority" issue: the U1 escape, RF GCPW gap, via-in-pad and microvia rules were never
applied. Values are unchanged; only 'mm' is added."""
import re
from pathlib import Path
K = Path(__file__).resolve().parents[2]
for p in (K / "pcb" / "radar65.kicad_dru", K / "project" / "radar65.kicad_dru"):
    t = p.read_text()
    n = re.sub(r"\((min|max|opt) ([0-9.]+)\)", r"(\1 \2mm)", t)
    p.write_text(n)
    print(p.parent.name, "units:", len(re.findall(r"\((?:min|max|opt) [0-9.]+mm\)", n)))
# verification: kicad-cli DRC report now names "U1 BGA escape" / custom rules (see verification/drc_report.rpt)
