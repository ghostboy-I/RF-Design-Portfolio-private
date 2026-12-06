#!/usr/bin/env python3
"""SIM_005 aggregation (from SIM_004 facsum06.py) of stepped load-step logs (.meas only; a log without .meas rows for a step = FAIL-TO-RUN, not counted).
Usage: facsum06.py <prefix> <stepvar> <N>  -> prints worst per window and writes <prefix>_summary.json"""
import sys, re, glob, json
from meas import parse
pre, var, N = sys.argv[1], sys.argv[2].lower(), int(sys.argv[3])
rows = {}; files = sorted(glob.glob(pre + "*_SIM005.log")); bad = []
for log in files:
    txt = open(log, errors="replace").read()
    if "Total elapsed" not in txt: bad.append(log); continue
    st, M = parse(log)
    for i, s in enumerate(st):
        k = int(float(re.search(rf"{var}=([\d.e+-]+)", s, re.I).group(1)))
        r = {x.lower(): M[x][i] for x in M if i < len(M[x]) and M[x][i] is not None}
        if r: rows[k] = r
LIM = {"v10_min": 0.95, "v10_max": 1.05, "v10_min_all": 0.95, "v18_min": 1.71, "v18_max": 1.90, "vco_min": 1.71, "vco_max": 1.90, "clk_min": 1.71, "clk_max": 1.90,
       "v12_min": 1.14, "v12_max": 1.32, "v12_min_all": 1.14, "v12_max_all": 1.32, "v33_min": 3.135, "v33_max": 3.465}
want = set(range(N)) if var != "run" else set(range(1, N+1))
miss = sorted(want - set(rows))
print(f"{pre}: {len(files)} logs ({len(bad)} without completion), {len(rows)} of {N} steps with .meas; missing {miss[:20]}{'...' if len(miss) > 20 else ''}")
out = {"n": len(rows), "missing": miss, "bad_logs": bad, "worst": {}}
for k, L in LIM.items():
    vals = {i: r[k] for i, r in rows.items() if k in r}
    if not vals: continue
    lo = k.endswith("min") or k.endswith("min_all")
    i = (min if lo else max)(vals, key=vals.get); v = vals[i]
    nf = sum(1 for x in vals.values() if (x < L if lo else x > L))
    srt = sorted(vals.values()); med = srt[len(srt)//2]
    out["worst"][k] = {"value": v, var: i, "n_fail": nf, "median": med}
    print(f"  {k:12s} worst {v:.5f} ({var} {i}) median {med:.5f} limit {L} {'PASS' if nf == 0 else 'FAIL'} margin {(v-L if lo else L-v)*1e3:+.2f} mV; failing {nf}")
json.dump({"rows": rows, **out}, open(pre.rstrip("_") + "_summary.json", "w"))
