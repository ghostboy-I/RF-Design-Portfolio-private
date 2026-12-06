#!/usr/bin/env python3
"""SIM_005 S7-rip AC-worst corners from S4 (1V0 H(4.4 MHz) max IDX 490, 1V8 H(4.4 MHz) max IDX 42), VIN 5.25, fsw 4.4 MHz, switching."""
from gen07 import ripple, FAC, bits
for idx in (490, 42):
    o = dict(VIN_NOM=5.25, VSTART=5.25, FSW="4.4meg"); o.update(FAC); o["IDX"] = idx
    n = ripple(f"S7rip_ac{idx}_SIM005", o, f"S7-rip at the S4 AC-worst corner IDX {idx}, VIN 5.25, fsw 4.4 MHz", 4.4e6)
    s = open(n + ".cir").read().replace(".param KPB=", bits("IDX", 9) + "\n.param KPB=", 1); open(n + ".cir", "w").write(s); print(n)
