#!/usr/bin/env python3
"""SIM_002 S7/S10: per-step window min/max from stepped transient raw files (partial runs that hit the 900 s runner timeout
keep their completed steps in the .raw; incomplete last steps, t_end < 0.999 ms, are dropped) and from .meas logs of fill runs.
Usage: facraw.py <set-prefix> -> prints per-rail worst values, worst IDX, count of steps, and saves JSON."""
import sys, re, glob, json, numpy as np
from rawtr import read
from meas import parse
pre = sys.argv[1]; rows = {}
NODES = {"v10": "v(vdd_1v0_rf)", "v18": "v(vdd_1v8_rf)", "vco": "v(vdd_1v8_vco)", "clk": "v(vdd_1v8_clk)", "v12": "v(vdd_1v2)", "v33": "v(vdd_3v3)", "vb2": "v(vb2_1v0)"}
for raw in sorted(glob.glob(pre + "[ab]_rev0.4.raw")):
    R = read(raw); partial = "Total elapsed" not in open(raw[:-4] + ".log", errors="replace").read()
    for st, t, V in R:
        if t[-1] < 0.999e-3: continue
        if st == R[-1][0] and partial: continue
        idx = int(float(re.search(r"idx=([\d.e+]+)", st).group(1))); m = (t >= 0.45e-3) & (t <= 1.0e-3)
        rows[idx] = {f"{k}_{f}": float(getattr(np, f)(V[n][m])) for k, n in NODES.items() for f in ("min", "max")}
for log in sorted(glob.glob(pre + "[ab]_r*_rev0.4.log")) + sorted(glob.glob(pre + "[ab]_rev0.4.log")):
    st, M = parse(log)
    if "v10_min" not in M: continue
    for i, s in enumerate(st):
        if i >= len(M["v10_min"]): break
        idx = int(float(re.search(r"idx=([\d.e+]+)", s).group(1)))
        rows[idx] = {f"{k}_{f}": M[f"{k}_{f}"][i] for k in NODES for f in ("min", "max") if f"{k}_{f}" in M}
LIM = {"v10_min": 0.95, "v10_max": 1.05, "v18_min": 1.71, "v18_max": 1.90, "vco_min": 1.71, "vco_max": 1.90, "clk_min": 1.71, "clk_max": 1.90, "v12_min": 1.14, "v12_max": 1.32, "v33_min": 3.135, "v33_max": 3.465}
print(f"{pre}: {len(rows)} of 256 corners; missing {sorted(set(range(256)) - set(rows))[:10]}{'...' if len(rows) < 246 else ''}")
out = {"n": len(rows), "worst": {}}
for k, L in LIM.items():
    vals = {i: r[k] for i, r in rows.items() if k in r}
    if not vals: continue
    i = (min if k.endswith("min") else max)(vals, key=vals.get); v = vals[i]
    nfail = sum(1 for x in vals.values() if (x < L if k.endswith("min") else x > L))
    out["worst"][k] = {"value": v, "idx": i, "n_fail": nfail}
    print(f"  {k:8s} worst {v:.4f} (idx {i}) limit {L}  {'PASS' if nfail == 0 else 'FAIL'} margin {(v-L if k.endswith('min') else L-v)*1e3:+.1f} mV; failing corners {nfail}")
json.dump({"rows": rows, **out}, open(pre + "_summary.json", "w"))
