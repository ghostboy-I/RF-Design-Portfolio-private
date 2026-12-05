#!/usr/bin/env python3
"""SIM_003 worst-corner ripple runs (switching, VIN 5.25, fsw 4.4 MHz): AC-worst corners from S4 (1V0 H(4.4M) max IDX 466, 1V8 IDX 474)
and the source-worst corner (C x0.8, ceramic ESR x2, L x0.8, FB x0.7, polymer and damper ESR low)."""
from gen05 import ripple, FAC, BITS
base = dict(VIN_NOM=5.25, VSTART=5.25, FSW="4.4meg")
for idx in (466, 474):
    o = dict(base); o.update({k: v.replace("{", "{").replace("b", f"b") for k, v in FAC.items()}); o["IDX"] = idx
    ripple(f"S7_ripple_ac{idx}_SIM003", o, f"S7 ripple at the S4 AC-worst corner IDX {idx}, VIN 5.25, fsw 4.4 MHz", 4.4e6)
    p = f"S7_ripple_ac{idx}_SIM003.cir"; s = open(p).read().replace(".param KPB=", BITS + "\n.param KPB=", 1); open(p, "w").write(s)
o = dict(base, CS=0.8, ESRM=2, L5M=0.8, L6M=0.8, FBM=0.7, P33="10m", P52="25m", PD="10m")
ripple("S7_ripple_wc_SIM003", o, "S7 ripple source-worst corner, VIN 5.25, fsw 4.4 MHz", 4.4e6)
