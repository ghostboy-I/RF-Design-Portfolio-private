#!/usr/bin/env python3
"""SIM_005: recompute the load-step window measures (same definitions as gen07.lsmeas) from a .raw for steps that reached t_end
(used only for runs whose LTspice process hung after simulating; incomplete steps are dropped). Writes <name>.rawmeas.json {step: {meas: val}}."""
import sys, json, re, numpy as np
from rawtr import read
p = sys.argv[1]; t0 = float(sys.argv[2]); tend = float(sys.argv[3])
R = [("v10", "v(vdd_1v0_rf)"), ("vb2", "v(vb2_1v0)"), ("v18", "v(vdd_1v8_rf)"), ("vco", "v(vdd_1v8_vco)"), ("clk", "v(vdd_1v8_clk)"), ("v12", "v(vdd_1v2)"), ("v33", "v(vdd_3v3)")]
out = {}
for st, t, V in read(p):
    if t[-1] < tend*0.9999: continue
    m = (t >= t0) & (t <= tend); r = {}
    for k, n in R: r[k+"_min"] = float(V[n][m].min()); r[k+"_max"] = float(V[n][m].max())
    m2 = (t >= 0.45e-3) & (t <= tend); r["v10_min_all"] = float(V["v(vdd_1v0_rf)"][m2].min()); r["v12_min_all"] = float(V["v(vdd_1v2)"][m2].min())
    out[st] = r
json.dump(out, open(p[:-4] + ".rawmeas.json", "w"), indent=0); print(len(out), "complete steps:", list(out))
