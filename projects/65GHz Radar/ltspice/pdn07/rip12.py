#!/usr/bin/env python3
"""SIM_005: VDD_1V2 (and VDD_3V3) ripple report (no Table 7-2 entry for these rails): pp, largest lines, line at fsw band."""
import sys, json, numpy as np
from rawfft import read_raw, spectrum, peaks
t, V = read_raw(sys.argv[1]); o = {}
for n in ("V(vdd_1v2)", "V(vdd_3v3)", "V(vb2_1v0)"):
    k = [x for x in V if x.lower() == n.lower()][0]; m = (t >= 0.35e-3) & (t <= 0.6e-3)
    f, a = spectrum(t, V[k], 0.35e-3, 0.6e-3); b = (f > 3.4e6) & (f < 4.6e6)
    fp, ap = peaks(f, a); top = sorted(zip(ap, fp), reverse=True)[:4]
    o[k] = {"pp_mV": float(np.ptp(V[k][m])*1e3), "fsw_line_uVrms": float(a[b].max()*1e6), "top": [(round(x/1e6, 3), round(y*1e6, 1)) for y, x in top]}
    print(k, o[k])
json.dump(o, open(sys.argv[1][:-4] + "_rip12.json", "w"))
