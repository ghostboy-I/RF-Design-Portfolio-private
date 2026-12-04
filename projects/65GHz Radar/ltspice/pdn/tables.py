#!/usr/bin/env python3
"""SIM_001: print Markdown tables from the LTspice logs (all numbers come from .meas lines)."""
import sys, glob, json, re
sys.path.insert(0, ".")
from steplog import parse
def mv(f, k):
    _, _, d = parse(f); return d.get(k, [])
def fmt(x, n=4): return "n/a" if x is None else f"{x:.{n}f}"
def agg(files, k, fn):
    v = [(f, l, x) for f in files for l, x in mv(f, k) if x is not None]
    return fn(v, key=lambda p: p[2]) if v else (None, None, None)
if __name__ == "__main__":
    groups = {"S7 factorial VUSB 4.75 V, KS 10": sorted(glob.glob("S7_load_wc_KS10?_rev0.3.log")),
              "S7 factorial VUSB 4.75 V, KS 1": sorted(glob.glob("S7_load_wc_KS1?_rev0.3.log")),
              "S7 factorial VUSB 5.25 V, KS 10": sorted(glob.glob("S7_load_wc_v525_KS10?_rev0.3.log")),
              "S7 factorial VUSB 5.25 V, KS 1": sorted(glob.glob("S7_load_wc_v525_KS1?_rev0.3.log")),
              "S7 Monte Carlo (100), KS 10": sorted(glob.glob("S7_load_mc?_rev0.3.log"))}
    lims = [("v10_min", 0.95, "min"), ("v10_max", 1.05, "max"), ("v18_min", 1.71, "min"), ("v18_max", 1.90, "max"), ("vco_min", 1.71, "min"),
            ("clk_min", 1.71, "min"), ("v12_min", 1.14, "min"), ("v12_max", 1.32, "max"), ("v33_min", 3.135, "min"), ("v33_max", 3.465, "max")]
    print("| Group | files | " + " | ".join(k for k, _, _ in lims) + " |"); print("|" + "---|" * (len(lims) + 2))
    for g, files in groups.items():
        if not files: continue
        cells = []
        for k, L, s in lims:
            f, l, x = agg(files, k, min if s == "min" else max)
            n = sum(1 for ff in files for _, y in mv(ff, k) if y is not None and ((s == "min" and y < L) or (s == "max" and y > L)))
            tot = sum(1 for ff in files for _, y in mv(ff, k) if y is not None)
            cells.append(f"{fmt(x)} ({'FAIL ' + str(n) + '/' + str(tot) if n else 'pass'})")
        print(f"| {g} | {len(files)} | " + " | ".join(cells) + " |")
