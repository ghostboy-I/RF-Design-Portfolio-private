#!/usr/bin/env python3
"""PCB_003: custom DRC rules (idempotent). U1 BGA escape: 0.10 mm clearance where either item touches the U1 courtyard, as stated in
manufacturing/fabrication_notes.md (track/space 'clearance 0.10 mm min ... BGA escape'); power netclass clearances
(0.12/0.15) otherwise win there and make 0.65 mm-pitch escape between the 0.35 mm VIPPO lands impossible."""
from pathlib import Path
K = Path(__file__).resolve().parents[2]
RULE = '''(rule "U1 BGA escape (PCB_003)"
  (condition "A.intersectsArea('U1_ESCAPE') || B.intersectsArea('U1_ESCAPE')")
  (constraint clearance (min 0.1)))
'''
for f in (K / "project" / "radar65.kicad_dru", K / "pcb" / "radar65.kicad_dru"):
    s = f.read_text()
    if "U1 BGA escape (PCB_003)" not in s:
        f.write_text(s.rstrip("\n") + "\n" + RULE)
print("ok")

# named rule area (no restrictions) that the rule condition refers to: the U1 escape box of pcb003_03_route.py
import pcbnew as P
from pcb003_common import load, save, mm
b = load()
for z in list(b.Zones()):
    if z.GetIsRuleArea() and z.GetZoneName() == "U1_ESCAPE":
        b.Remove(z)
z = P.ZONE(b); z.SetIsRuleArea(True); z.SetZoneName("U1_ESCAPE")
ls = P.LSET(); [ls.AddLayer(l) for l in (P.F_Cu, P.In1_Cu, P.In2_Cu, P.In3_Cu, P.In4_Cu, P.B_Cu)]
z.SetLayerSet(ls)
z.SetDoNotAllowTracks(False); z.SetDoNotAllowVias(False); z.SetDoNotAllowPads(False)
z.SetDoNotAllowZoneFills(False); z.SetDoNotAllowFootprints(False)
o = z.Outline(); o.NewOutline()
for x, y in [(116.6, 127.6), (127.4, 127.6), (127.4, 138.4), (116.6, 138.4)]:
    o.Append(mm(x), mm(y))
b.Add(z); save(b)
