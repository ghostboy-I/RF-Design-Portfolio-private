#!/usr/bin/env python3
"""SIM_006 single-point netlists (coordinator instruction: no long .step under Wine). One LTspice call per point."""
import gen08 as g, re
from pathlib import Path
H = Path(__file__).parent; Q = []
def sub(v, ks, J, extra=None, tag=""):
    o = dict(TE="100n", VIN_NOM=4.75, VSTART=4.75, KS=ks); o.update(g.SUB); o["VSM"] = 1; o.update(extra or {})
    return g.loadstep(f"SP61_{v}_KS{ks}_J{J}{tag}{g.SUF}", v, o, f"* J list (single point, 200n max step as the stepped set)\n.param J={J}\n{g.bits('J', 7)}", f"S6-1 single point J {J}, KS {ks}{tag}")
for v in ("V0", "Vb", "Va3", "Va1"):
    for J in (4, 68, 0): Q.append(sub(v, 1, J))
for J in (0, 4, 68): Q.append(sub("Va3", 10, J))
Q.append(sub("Vl", 1, 4))
for ks in (1, 10): Q.append(sub("Va1", ks, 4, dict(RSNS=1), "_rsns1"))
# start-up: split the 2-step S63 files into single KS points
for v in ("V0", "Vb", "Va3", "Va1"):
    s = (H / f"S63_maxC_{v}_SIM006.cir").read_text()
    for ks in (1, 10):
        n = f"SP63_maxC_{v}_KS{ks}_SIM006"; (H / f"{n}.cir").write_text(s.replace(".step param KS list 1 10", f".param KS={ks}").replace(f"S63_maxC_{v}", n)); Q.append(n)
for v in ("V0", "Vb", "Va3", "Va1"): Q.append(f"S64_rip_{v}_SIM006")
open(H / "queue_sp.txt", "w").write(" ".join(Q)); print(len(Q))
