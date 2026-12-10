#!/usr/bin/env python3
"""PCB_003 step 1: bring the CD_019 S1 supervisor into the board.
- adds U6 (TPS38A010122DSKRQ1, DSK0010C land), R110-R113, C100-C104, TP16 if missing (placed below U1, top side,
  away from the antenna/feed area which is y < 128 and the TX columns x > 128)
- re-applies every pad net from the KiCad schematic netlist (U2.16 -> PMIC_PGOOD, U1.H13 -> PGOOD_GPIO, ...)
- sets symbol paths / fields so schematic parity holds
Idempotent: existing footprints are moved back to the table position, nets re-applied."""
import json
import pcbnew as P
from pcb003_common import fpref, load, save, knet, net, V2, NP, F, K

PL = {   # ref: (x, y, rot, side)   free top-side pocket below U1 found from a courtyard/copper occupancy scan
    "U6":   (116.6, 147.6, 0, "F"),
    "R112": (113.85, 144.6, 0, "F"), "R113": (113.85, 145.6, 0, "F"), "C104": (113.85, 146.6, 0, "F"),
    "R110": (113.85, 147.6, 0, "F"), "R111": (113.85, 148.6, 0, "F"),
    "C103": (119.6, 145.6, 0, "F"), "C101": (119.9, 146.85, 0, "F"), "C100": (119.6, 148.1, 0, "F"),
    "C102": (119.6, 149.1, 0, "F"),   # top-to-bottom order matches U6 pins 9, 8, 7, 6
    "TP16": (110.6, 148.0, 0, "F"),
}


def main():
    b = load()
    comps, _ = NP.parse()
    C = {c["ref"]: c for c in comps}
    paths = json.load(open(K / "scripts" / "sym_paths.json"))
    kn = knet()
    for ref, (x, y, rot, side) in PL.items():
        fp = fpref(b, ref)
        if fp is None:
            lib, _, nm = F.FP_ASSIGN[ref][0].partition(":")
            lp = str(F.LIBDIR) if lib == "radar65" else f"{F.SYS}/{lib}.pretty"
            fp = P.FootprintLoad(lp, nm)
            fp.SetFPID(P.LIB_ID(lib, nm))
            fp.SetReference(ref)
            b.Add(fp)
        if fp.IsFlipped() != (side == "B"):
            fp.Flip(fp.GetPosition(), P.FLIP_DIRECTION_LEFT_RIGHT)
        fp.SetPosition(V2(x, y)); fp.SetOrientationDegrees(rot)
        c = C[ref]
        fp.SetValue(c["value"])
        for fk, fv in {"Manufacturer": c["manufacturer"], "MPN": c["mpn"], "Notes": c["note"]}.items():
            fp.SetField(fk, fv); fp.GetField(fk).SetVisible(False)
        if ref != "U6" and ref != "TP16":
            fp.Reference().SetVisible(False)
    # pad nets + paths for every netlist component
    for ref, c in C.items():
        fp = fpref(b, ref)
        if fp is None:
            raise SystemExit(f"{ref} missing on board")
        fp.SetPath(P.KIID_PATH(paths[ref]))
        pn = kn.get(ref, {})
        for pad in fp.Pads():
            n = pn.get(pad.GetNumber())
            if n:
                if pad.GetNetname() != n:
                    print(f"net change {ref}.{pad.GetNumber()}: {pad.GetNetname() or '-'} -> {n}")
                pad.SetNet(net(b, n))
    # repair: coupon-tab GND tie strips (L2/L5, x = 120) must stay GND (a trial route via once renamed them)
    for t in b.GetTracks():
        if t.GetClass() == "PCB_TRACK" and t.GetLayer() in (P.In1_Cu, P.In4_Cu) and \
                abs(P.ToMM(t.GetStart().x) - 120.0) < 1e-3 and abs(P.ToMM(t.GetEnd().x) - 120.0) < 1e-3:
            t.SetNet(net(b, "GND"))
    P.ZONE_FILLER(b).Fill(b.Zones())
    save(b)


if __name__ == "__main__":
    main()
