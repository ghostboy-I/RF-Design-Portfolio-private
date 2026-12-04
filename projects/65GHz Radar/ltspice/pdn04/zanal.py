#!/usr/bin/env python3
"""SIM_002 S13-2: closed-loop |Z| peak / |Z(1 kHz)| at VB2_1V0 (P=0), VDD_1V0_RF and VDD_1V8_RF (P=1)."""
import sys, re, numpy as np
from rawac import read
worst = {}
for st, f, V in read(sys.argv[1]):
    g = dict(re.findall(r"(\w+)=([\d.e+-]+)", st)); P = int(float(g["p"]))
    for n in (["v(vb2_1v0)"] if P == 0 else ["v(vdd_1v0_rf)", "v(vdd_1v8_rf)"]):
        z = np.abs(V[n]); r = z.max()/z[0]; k = int(np.argmax(z))
        w = worst.get(n)
        if w is None or r > w[0]: worst[n] = (r, z[0]*1e3, z[k]*1e3, f[k], st)
for n, (r, z0, zp, fp, st) in worst.items():
    print(f"{n}: worst peak/|Z(1k)| = {r:.2f} ({'PASS' if r <= 2 else 'FAIL'} <=2) |Z(1k)| {z0:.3f} mohm peak {zp:.2f} mohm @ {fp/1e3:.1f} kHz [{st}]")
