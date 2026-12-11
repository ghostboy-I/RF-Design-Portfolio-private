"""PCB_004 step 9: C12 (PMIC VIN decoupling, B.Cu) pad 2 (GND) overlapped the U2.6 PMIC_SDA via-in-pad (0.003 mm copper,
0.078 mm hole clearance). Move C12 by DX in x; track endpoints sitting on its pad centres follow. Usage: pcb004_09_c12.py [DX] [out]"""
import sys
from pcb003_common import *  # noqa
dx = float(sys.argv[1]) if len(sys.argv) > 1 else -0.15
out = sys.argv[2] if len(sys.argv) > 2 else None
b = load(); fp = b.FindFootprintByReference("C12")
old = {(p.GetPosition().x, p.GetPosition().y) for p in fp.Pads()}
d = P.VECTOR2I(mm(dx), 0); n = 0
for t in b.GetTracks():
    if t.Type() == P.PCB_VIA_T:
        continue
    for get, set_ in ((t.GetStart, t.SetStart), (t.GetEnd, t.SetEnd)):
        q = get()
        if (q.x, q.y) in old and t.IsOnLayer(P.B_Cu):
            set_(q + d); n += 1
fp.SetPosition(fp.GetPosition() + d)
P.ZONE_FILLER(b).Fill(b.Zones())
b.Save(out) if out else save(b)
print("C12 moved", dx, "mm; track endpoints moved", n)
