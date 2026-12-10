#!/usr/bin/env python3
"""PCB_003: filled + capped via-in-pad (VIPPO, 0.20/0.35, same process as the U1 BGA vias, fabrication_notes) for
pads whose F.Cu escape is boxed in by neighbouring copper. Idempotent (group 'pcb003:vippo').
U2 pads 5 (PMIC_SCL), 6 (PMIC_SDA): the left exit is blocked by R10/R11 VIN_5V pads and vias (0.05 mm channel).
U2 pads 16 (PMIC_PGOOD), 19 (PMIC_NINT): same on the right side (TP7/TP10/L2 copper).
U1 H13 (PGOOD_GPIO, new in CD_019): every other used U1 ball already has a VIPPO via."""
import pcbnew as P
from pcb003_common import fpref, load, save, clear_group, group, net, pad_xy, V2, mm

LIST = [("U2", "5", 0.15), ("U2", "6", 0.15), ("U2", "16", 0.0), ("U2", "19", 0.0), ("U1", "H13", 0.0)]   # (ref, pad, x shift mm: U2.5/6 vias moved to the inner pad end, clear of C12 on B.Cu)


def main():
    b = load()
    clear_group(b, "pcb003:vippo")
    items = []
    for ref, pad, dx in LIST:
        fp = fpref(b, ref)
        pd = [p for p in fp.Pads() if p.GetNumber() == pad][0]
        v = P.PCB_VIA(b); v.SetPosition(pd.GetPosition() + V2(dx, 0) - V2(0, 0)); v.SetViaType(P.VIATYPE_THROUGH)
        v.SetLayerPair(P.F_Cu, P.B_Cu); v.SetWidth(mm(0.35)); v.SetDrill(mm(0.20)); v.SetNet(pd.GetNet())
        b.Add(v); items.append(v)
    group(b, "pcb003:vippo", items)
    save(b)


if __name__ == "__main__":
    main()
