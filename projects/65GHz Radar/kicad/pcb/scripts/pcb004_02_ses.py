"""PCB_004 step 2: import Freerouting SES (existing tracks are locked/fixed). Usage: pcb004_02_ses.py [out.kicad_pcb]"""
import sys
from pcb003_common import *  # noqa
b = load()
n0 = len(b.GetTracks())
ok = P.ImportSpecctraSES(b, str(PCB.parent / "freerouting" / "radar65.ses"))
P.ZONE_FILLER(b).Fill(b.Zones())
print("import", ok, "tracks", n0, "->", len(b.GetTracks()))
if len(sys.argv) > 1:
    b.Save(sys.argv[1])
else:
    save(b)
