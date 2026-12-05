#!/usr/bin/env python3
"""SIM_003 factorial aggregation (from SIM_002 facraw.py): per-step .meas from complete logs; for runs that hit the 900 s runner timeout
the completed steps are taken from the .raw (last, possibly incomplete step dropped). Usage: facsum.py <glob-prefix> <stepvar> <ncorners> <t0> <tend>"""
import sys, re, glob, json, numpy as np
from rawtr import read
from meas import parse
pre, var, N, t0, tend = sys.argv[1], sys.argv[2].lower(), int(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
NODES = {"v10": "v(vdd_1v0_rf)", "v18": "v(vdd_1v8_rf)", "vco": "v(vdd_1v8_vco)", "clk": "v(vdd_1v8_clk)", "v12": "v(vdd_1v2)", "v33": "v(vdd_3v3)", "vb2": "v(vb2_1v0)"}
rows = {}; src = {}
for log in sorted(glob.glob(pre + "*_SIM003.log")):
    txt = open(log, errors="replace").read()
    if "Total elapsed" in txt and "Measurement:" in txt:
        st, M = parse(log)
        for i, s in enumerate(st):
            k = int(float(re.search(rf"{var}=([\d.e+]+)", s).group(1)))
            rows[k] = {x: M[x][i] for x in M if i < len(M[x]) and M[x][i] is not None}; src[k] = "meas"
    else:
        try: R = read(log[:-4] + ".raw")
        except Exception: continue
        for st_, t, V in R[:-1]:
            if not re.search(rf"{var}=", st_): continue
            if t[-1] < tend*0.999: continue
            k = int(float(re.search(rf"{var}=([\d.e+]+)", st_).group(1))); m = (t >= t0) & (t <= tend)
            rows[k] = {f"{a}_{f}": float(getattr(np, f)(V[n][m])) for a, n in NODES.items() for f in ("min", "max")}; src[k] = "raw"
LIM = {"v10_min": 0.95, "v10_max": 1.05, "v18_min": 1.71, "v18_max": 1.90, "vco_min": 1.71, "vco_max": 1.90, "clk_min": 1.71, "clk_max": 1.90, "v12_min": 1.14, "v12_max": 1.32, "v33_min": 3.135, "v33_max": 3.465}
miss = sorted(set(range(N)) - set(rows))
print(f"{pre}: {len(rows)} of {N} corners ({sum(1 for v in src.values() if v=='raw')} from raw); missing {miss}")
out = {"n": len(rows), "missing": miss, "worst": {}}
for k, L in LIM.items():
    vals = {i: r[k] for i, r in rows.items() if k in r}
    if not vals: continue
    i = (min if k.endswith("min") else max)(vals, key=vals.get); v = vals[i]
    nf = sum(1 for x in vals.values() if (x < L if k.endswith("min") else x > L))
    out["worst"][k] = {"value": v, var: i, "n_fail": nf}
    print(f"  {k:8s} worst {v:.4f} ({var} {i}) limit {L}  {'PASS' if nf == 0 else 'FAIL'} margin {(v-L if k.endswith('min') else L-v)*1e3:+.1f} mV; failing {nf}")
json.dump({"rows": rows, **out}, open(pre.rstrip("_") + "_summary.json", "w"))
