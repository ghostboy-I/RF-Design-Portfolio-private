#!/usr/bin/env python3
"""SIM_007: aggregate SP71 single-point .meas logs (Vb) -> S71_SIM007_summary.json. A log without 'Total elapsed' or without .meas is reported missing."""
import re, glob, json
from meas import parse
LIM = {"v10_min": (0.95, "lo"), "v10_max": (1.05, "hi"), "v18_min": (1.71, "lo"), "v18_max": (1.90, "hi"), "vco_min": (1.71, "lo"), "clk_min": (1.71, "lo"),
       "v12_min": (1.14, "lo"), "v12_max": (1.26, "hi"), "v33_min": (3.135, "lo"), "v33_max": (3.465, "hi")}
out = {}
for ks in (1, 10):
    rows = {}; bad = []
    for log in sorted(glob.glob(f"SP71_Vb_KS{ks}_J*_SIM007.log")):
        J = int(re.search(r"_J(\d+)_", log).group(1)); t = open(log, errors="replace").read().replace("\x00", "")
        if "Total elapsed" not in t: bad.append(J); continue
        r = {m.group(1).lower(): float(m.group(2)) for m in re.finditer(r"^(\w+): .*?=([-+\d.eE]+)", t, re.M)}
        if r: rows[J] = r
        else: bad.append(J)
    exp = set(range(0, 128, 2)) if ks == 1 else {0, 4, 6, 22, 68, 70, 90, 126}; W = {}
    for k, (L, d) in LIM.items():
        vals = {j: r[k] for j, r in rows.items() if k in r}
        j = (min if d == "lo" else max)(vals, key=vals.get)
        W[k] = dict(val=vals[j], J=j, nfail=sum(1 for x in vals.values() if (x < L if d == "lo" else x > L)))
    for k in ("fb2_min", "fb1_min", "ok_min", "vb2_min", "vin5_min"):
        vals = {j: r[k] for j, r in rows.items() if k in r}; j = min(vals, key=vals.get); W[k] = dict(val=vals[j], J=j)
    W["n_v10_below_0955"] = sum(1 for r in rows.values() if r["v10_min"] < 0.955)
    W["n_fb2_below_0971"] = sum(1 for r in rows.values() if r["fb2_min"] < 0.971); W["n_fb2_below_0960"] = sum(1 for r in rows.values() if r["fb2_min"] < 0.960)
    W["n_fb1_below_1171"] = sum(1 for r in rows.values() if r["fb1_min"] < 1.171)
    W["J0_dc"] = {k: rows.get(0, {}).get(k) for k in ("v10_dc", "vb2_dc", "v12_dc", "vb1_dc")}
    out[f"KS{ks}"] = dict(n=len(rows), missing=sorted(exp - set(rows)), bad=bad, worst=W, rows=rows)
    print(f"KS{ks} n={len(rows)} missing={sorted(exp-set(rows))} bad={bad}"); [print("  ", k, v) for k, v in W.items()]
json.dump(out, open("S71_SIM007_summary.json", "w"), indent=0)
