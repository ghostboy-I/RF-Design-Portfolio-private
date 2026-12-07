#!/usr/bin/env python3
"""SIM_006 S6-1/S6-6 aggregation of stepped .meas logs per variant -> s61_summary.json. A step without .meas rows is not counted (reported missing)."""
import re, glob, json, sys
from meas import parse
LIM = {"v10_min": (0.95, "lo"), "v10_max": (1.05, "hi"), "v18_min": (1.71, "lo"), "v18_max": (1.90, "hi"), "vco_min": (1.71, "lo"), "clk_min": (1.71, "lo"),
       "v12_min": (1.14, "lo"), "v12_max": (1.26, "hi"), "v33_min": (3.135, "lo"), "v33_max": (3.465, "hi")}
out = {}
for v in ("V0", "Vl", "Va1", "Va2", "Va3", "Vb"):
    for ks in (1, 10):
        rows = {}; bad = []
        for log in sorted(glob.glob(f"S61*_{v}_KS{ks}*_SIM006.log")):
            if "Total elapsed" not in open(log, errors="replace").read(): bad.append(log); continue
            st, M = parse(log)
            for i, s in enumerate(st):
                j = int(float(re.search(r"j=([\d.e+-]+)", s, re.I).group(1)))
                r = {x.lower(): M[x][i] for x in M if i < len(M[x]) and M[x][i] is not None}
                if r: rows[j] = r
        miss = sorted((set(range(0, 128, 2)) if ks == 1 else {0,4,6,22,68,70,90,126}) - set(rows)); W = {}
        for k, (L, d) in LIM.items():
            vals = {j: r[k] for j, r in rows.items() if k in r}
            if not vals: continue
            j = (min if d == "lo" else max)(vals, key=vals.get)
            W[k] = dict(val=vals[j], J=j, nfail=sum(1 for x in vals.values() if (x < L if d == "lo" else x > L)))
        v10 = {j: r["v10_min"] for j, r in rows.items()}; W["n_below_0955"] = sum(1 for x in v10.values() if x < 0.955)
        W["ok_min"] = min(r.get("ok_min", 1) for r in rows.values()) if rows else None
        n = rows.get(0, {}); W["J0_dc"] = {k: n.get(k) for k in ("v10_dc", "vb2_dc", "v12_dc", "vb1_dc")}
        out[f"{v}_KS{ks}"] = dict(n=len(rows), missing=miss, bad=bad, worst=W, rows=rows)
        print(f"{v:4s} KS{ks:2d} n={len(rows)} miss={miss[:8]} | 1V0 min {W['v10_min']['val']:.5f} (J{W['v10_min']['J']}) <0.955:{W['n_below_0955']} max {W['v10_max']['val']:.5f} | "
              f"1V2 min {W['v12_min']['val']:.5f} (J{W['v12_min']['J']}) max {W['v12_max']['val']:.5f} | 1V8 {W['v18_min']['val']:.4f} VCO {W['vco_min']['val']:.4f} | OKmin {W['ok_min']} | DC J0 {W['J0_dc']}" if rows else f"{v} KS{ks} no data")
json.dump(out, open("s61_summary.json", "w"), indent=0)
