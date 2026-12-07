#!/usr/bin/env python3
"""SIM_006 S6-4: pp and fsw-band (3.4-4.6 MHz) line, 0.35-0.6 ms, for rails without a Table 7-2 entry and the buck nodes (SIM_005 rip12 method)."""
import sys, json, numpy as np
from rawfft import read_raw, spectrum
t, V = read_raw(sys.argv[1]); o = {}
for n in ("V(vdd_1v0_rf)", "V(vdd_1v8_rf)", "V(vdd_1v2)", "V(vb1_1v2)", "V(vb2_1v0)", "V(vdd_3v3)"):
    k = [x for x in V if x.lower() == n.lower()][0]; m = (t >= 0.35e-3) & (t <= 0.6e-3)
    f, a = spectrum(t, V[k], 0.35e-3, 0.6e-3); b = (f > 3.4e6) & (f < 4.6e6)
    o[n.lower()] = {"pp_mV": float(np.ptp(V[k][m])*1e3), "fsw_line_uVrms": float(a[b].max()*1e6)}
print(json.dumps(o)); json.dump(o, open(sys.argv[1][:-4] + "_rip.json", "w"))
