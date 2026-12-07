#!/usr/bin/env python3
"""SIM_007 single-point Zout (SIM_006 zanal08 method): |Z| peak 1 kHz-1 MHz with 1 A AC injection."""
import sys, json, numpy as np
from rawac import read
p = sys.argv[1]; st, f, V = read(p)[0]; m = f <= 1e6; row = {}
for n in ("v(vdd_1v0_rf)", "v(vdd_1v8_rf)", "v(vdd_1v2)"):
    z = np.abs(V[n])*1e3; k = int(np.argmax(z[m])); row[n] = [round(float(z[m][k]), 3), round(float(f[m][k]/1e3), 1)]
np.savez_compressed(p[:-4] + "_z.npz", f=f, **{n[2:-1]: np.abs(V[n]) for n in ("v(vdd_1v0_rf)", "v(vdd_1v8_rf)", "v(vdd_1v2)")})
json.dump(row, open(p[:-4] + "_z.json", "w")); print(json.dumps(row))
