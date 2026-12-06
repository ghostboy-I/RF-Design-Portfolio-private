#!/usr/bin/env python3
"""SIM_005 aggregation: agg.py <prefix> <var> <N> [even]. Merges (1) completed stepped logs <prefix>*_SIM005.log (.meas),
(2) <prefix>*.hung.rawmeas.json (raw extraction of complete steps of runs whose LTspice process hung), (3) single re-runs RR_<prefix>*_SIM005.log
which REPLACE the stepped value of that step (impossible-value re-runs). Writes <prefix>_final.json and prints worst per window."""
import sys, re, glob, json
from meas import parse
pre, var, N = sys.argv[1], sys.argv[2].lower(), int(sys.argv[3]); even = len(sys.argv) > 4
rows, src = {}, {}
for log in sorted(glob.glob(pre + "*_SIM005.log")):
    t = open(log, errors="replace").read()
    if "Total elapsed" not in t or log.endswith(".hung.log"): continue
    st, M = parse(log)
    for i, s in enumerate(st):
        k = int(float(re.search(rf"{var}=([\d.e+-]+)", s, re.I).group(1))); r = {x.lower(): M[x][i] for x in M if i < len(M[x]) and M[x][i] is not None}
        if r: rows[k] = r; src[k] = "step"
for js in glob.glob(pre + "*.hung.rawmeas.json"):
    for s, r in json.load(open(js)).items():
        k = int(float(s.split("=")[1]))
        if k not in rows: rows[k] = r; src[k] = "raw(hung)"
for log in glob.glob("RR_" + pre + "*_SIM005.log"):
    k = int(re.search(rf"_{var}(\d+)", log, re.I).group(1)); st, M = parse(log)
    if M: old = rows.get(k, {}).get("v10_min"); rows[k] = {x.lower(): v[0] for x, v in M.items() if v}; src[k] = f"single re-run (stepped v10_min {old})"
LIM = {"v10_min": 0.95, "v10_max": 1.05, "v18_min": 1.71, "v18_max": 1.90, "vco_min": 1.71, "vco_max": 1.90, "clk_min": 1.71, "clk_max": 1.90,
       "v12_min": 1.14, "v12_max": 1.32, "v33_min": 3.135, "v33_max": 3.465}
want = set(range(0, N, 2) if even else (range(1, N+1) if var == "run" else range(N)))
miss = sorted(want - set(rows))
print(f"{pre}: {len(rows)} of {len(want)} steps; missing {miss}; re-runs/raw: { {k: v for k, v in src.items() if v != 'step'} }")
out = {"n": len(rows), "missing": miss, "src": {k: v for k, v in src.items() if v != "step"}, "worst": {}}
for k, L in LIM.items():
    vals = {i: r[k] for i, r in rows.items() if k in r}; lo = k.endswith("min")
    i = (min if lo else max)(vals, key=vals.get); v = vals[i]; nf = sum(1 for x in vals.values() if (x < L if lo else x > L)); med = sorted(vals.values())[len(vals)//2]
    out["worst"][k] = {"value": v, var: i, "n_fail": nf, "median": med}
    print(f"  {k:8s} worst {v:.5f} ({var} {i}) median {med:.5f} limit {L} {'PASS' if nf == 0 else 'FAIL'} margin {(v-L if lo else L-v)*1e3:+.2f} mV; failing {nf}")
json.dump({"rows": rows, **out}, open(pre.rstrip("_") + "_final.json", "w"))
