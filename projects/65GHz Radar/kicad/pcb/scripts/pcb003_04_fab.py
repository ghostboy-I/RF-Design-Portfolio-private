#!/usr/bin/env python3
"""PCB_003 step 4 (idempotent):
- re-load J2, L1, L2 from the project library (PJ-202AH slots, DFE252012F 0.8x2.0 land) keeping place/nets/fields
- 3 U1 local fiducials (KiCad Fiducial_1mm_Mask2mm, top side, non-collinear around U1)
- D1 / VIN_OR heat-spreading copper: an L4 VIN_OR pour in the free L4 area below the TX feeds (x > 137.5)
- U1 escape keep-out check is in pcb003_03_route.py; outline is verified (report only)."""
import pcbnew as P
from pcb003_common import fpref, load, save, V2, F, clear_group, group, net, mm

FID_POS = {"FID1": (110.0, 145.2), "FID2": (122.6, 148.2), "FID3": (139.0, 130.2)}   # free-area scan (PCB_003), non-collinear around U1


def swap(b, ref):
    old = fpref(b, ref)
    lib, _, nm = F.FP_ASSIGN[ref][0].partition(":")
    new = P.FootprintLoad(str(F.LIBDIR) if lib == "radar65" else f"{F.SYS}/{lib}.pretty", nm)
    new.SetFPID(P.LIB_ID(lib, nm))
    new.SetReference(ref); new.SetValue(old.GetValue()); new.SetPath(old.GetPath())
    for f in old.GetFields():
        if f.GetName() not in ("Reference", "Value", "Footprint", "Datasheet", "Description"):
            new.SetField(f.GetName(), f.GetText()); new.GetField(f.GetName()).SetVisible(False)
    new.SetPosition(old.GetPosition())
    if old.IsFlipped():
        new.Flip(new.GetPosition(), P.FLIP_DIRECTION_LEFT_RIGHT)
    new.SetOrientation(old.GetOrientation())
    nets = {p.GetNumber(): p.GetNet() for p in old.Pads()}
    b.Remove(old); b.Add(new)
    for p in new.Pads():
        if p.GetNumber() in nets:
            p.SetNet(nets[p.GetNumber()])


def fiducials(b):
    for fp in list(b.GetFootprints()):
        if fp.GetReference().startswith("FID"):
            b.Remove(fp)
    for ref, (x, y) in FID_POS.items():
        fp = P.FootprintLoad(f"{F.SYS}/Fiducial.pretty", "Fiducial_1mm_Mask2mm")
        fp.SetFPID(P.LIB_ID("Fiducial", "Fiducial_1mm_Mask2mm"))
        fp.SetReference(ref); fp.SetValue("Fiducial_U1"); fp.Reference().SetVisible(False)
        fp.SetAttributes(fp.GetAttributes() | P.FP_BOARD_ONLY | P.FP_EXCLUDE_FROM_BOM)   # not in the netlist; kept in pos files for the placer
        fp.SetPosition(V2(x, y)); b.Add(fp)


def d1_copper(b):
    name = "pcb003:d1_l4"
    clear_group(b, name)
    z = P.ZONE(b); z.SetLayer(P.In3_Cu); z.SetNet(net(b, "VIN_OR")); z.SetZoneName("L4_VIN_OR_D1_heat")
    o = z.Outline(); o.NewOutline()
    for x, y in [(137.6, 140.8), (159.4, 140.8), (159.4, 149.4), (137.6, 149.4)]:
        o.Append(mm(x), mm(y))
    z.SetLocalClearance(mm(0.3)); z.SetMinThickness(mm(0.25))
    z.SetPadConnection(P.ZONE_CONNECTION_FULL); z.SetAssignedPriority(1)
    b.Add(z); group(b, name, [z])


def main():
    b = load()
    for r in ("J2", "L1", "L2"):
        swap(b, r)
    fiducials(b)
    d1_copper(b)
    P.ZONE_FILLER(b).Fill(b.Zones())
    save(b)


if __name__ == "__main__":
    main()
