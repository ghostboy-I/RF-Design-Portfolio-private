"""PCB_004 step 2: import Freerouting SES (existing tracks are locked/fixed). Usage: pcb004_02_ses.py [out.kicad_pcb]"""
import sys
from pcb003_common import *  # noqa
b = load()
n0 = len(b.GetTracks())
import re
ses = PCB.parent / "freerouting" / "radar65.ses"
fix = ses.with_name("radar65_kicad.ses")
# Freerouting 2.6 quotes the layer name "L3_SIG_PWR" in (path ...); KiCad 10 SES import then skips those wires
# ("session items skipped ... unresolved layer"). Unquote layer names in a copy before import.
fix.write_text(re.sub(r'\(path "([^"\s]+)"', r'(path \1', ses.read_text()))
ok = P.ImportSpecctraSES(b, str(fix))
P.ZONE_FILLER(b).Fill(b.Zones())
print("import", ok, "tracks", n0, "->", len(b.GetTracks()))
if len(sys.argv) > 1:
    b.Save(sys.argv[1])
else:
    save(b)
