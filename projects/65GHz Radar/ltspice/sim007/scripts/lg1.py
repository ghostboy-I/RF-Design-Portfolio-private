#!/usr/bin/env python3
"""SIM_007 single-point loop gain (SIM_006 lganal08 method: T=-V(FB_Bx_S)/V(FBx), Buck3 at VB3_1V8)."""
import sys, json
from rawac import read
from lgcore import margins
p = sys.argv[1]; st, f, V = read(p)[0]; row = {}
for b, o, fb in (("B1", "v(fb_b1_s)", "v(fb1)"), ("B2", "v(fb_b2_s)", "v(fb2)"), ("B3", "v(vb3_1v8)", "v(fb3)")):
    row[b] = margins(f, -V[o]/V[fb])[0]
json.dump(row, open(p[:-4] + "_margins.json", "w"), indent=0); print(json.dumps(row))
