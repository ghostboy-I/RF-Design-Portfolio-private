#!/usr/bin/env python3
"""SIM_005 S4 (from SIM_003 s4anal.py): filter transfer H(f) with ideal buck sources + 3 mohm, 256 unique corners (even IDX; VSM inert).
Limits: H(3.6/4/4.4 MHz) <= -41.3 dB (1V0), -43.1 dB (1V8); peaking < 1 MHz <= 6 dB; VCO/RF, CLK/RF <= 6 dB. VDD_1V2 reported (no filter)."""
import sys, re, json, glob, numpy as np
from rawac import read
db = lambda x: 20*np.log10(np.abs(x)); rs = []
for p in sys.argv[1:]:
    for st, f, V in read(p):
        idx = int(float(dict(re.findall(r"(\w+)=([\d.e+-]+)", st))["idx"])); lo = f < 1e6; r = {"idx": idx}
        for n, k in (("v(vdd_1v0_rf)", "1V0"), ("v(vdd_1v8_rf)", "1V8"), ("v(vdd_1v2)", "1V2")):
            h = db(V[n]); r[k+"_pk_dB"] = float(h[lo].max()); r[k+"_fpk"] = float(f[lo][np.argmax(h[lo])])
            for fx in (3.6e6, 4e6, 4.4e6): r[f"{k}_H{fx/1e6:g}M"] = float(np.interp(fx, f, h))
        for n, k in (("v(vdd_1v8_vco)", "VCO"), ("v(vdd_1v8_clk)", "CLK")):
            r[k+"_RF_pk_dB"] = float(db(V[n]/V["v(vdd_1v8_rf)"])[lo].max())
        rs.append(r)
json.dump(rs, open("S4_rows_" + sys.argv[1].split("/")[-1][:-4] + ".json", "w"))
