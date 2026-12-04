#!/usr/bin/env python3
"""SIM_001: summarise stepped load-step logs: per measurement min/max over steps with the step label; decode factorial IDX."""
import sys, re, json
sys.path.insert(0, ".")
from steplog import parse
LIM = {"v10_min": (0.95, None), "v10_max": (None, 1.05), "v18_min": (1.71, None), "v18_max": (None, 1.90), "vco_min": (1.71, None),
       "vco_max": (None, 1.90), "clk_min": (1.71, None), "v12_min": (1.14, None), "v12_max": (None, 1.32), "v33_min": (3.135, None), "v33_max": (None, 3.465),
       "vin5_min": (2.8, None), "hdrm33": (0.5, None)}
def decode(lbl):
    m = re.search(r"idx=(\d+)", lbl)
    if not m: return lbl
    i = int(m.group(1)); b = [(i >> k) & 1 for k in range(6)]
    return lbl + f" [VSM {0.98+0.04*b[0]:.2f}, C x{0.8+0.2*b[1]:.1f}, Lbead x{0.7+0.6*b[2]:.1f}, DCR x{1+0.3*b[3]:.1f}, ESR x{1+b[4]}, Ppoly {40+40*b[5]} mohm]"
out = {}
for f in sys.argv[1:]:
    ver, steps, d = parse(f); r = {"simulator": ver, "n_steps": len(steps) or 1}
    for k, (lo, hi) in LIM.items():
        v = [(l, x) for l, x in d.get(k, []) if x is not None]
        if not v: continue
        worst = min(v, key=lambda p: p[1]) if lo is not None else max(v, key=lambda p: p[1])
        nfail = sum(1 for _, x in v if (lo is not None and x < lo) or (hi is not None and x > hi))
        r[k] = {"worst": worst[1], "at": decode(worst[0]), "limit": lo if lo is not None else hi, "n_fail": nfail, "n": len(v),
                "result": "FAIL" if nfail else "PASS"}
    for k in ("t10_settle", "v10_droop_dyn", "t12_settle", "eff_total", "eff_pmic", "p_usb"):
        v = [x for _, x in d.get(k, []) if x is not None]
        if v: r[k] = {"min": min(v), "max": max(v)}
    out[f] = r
print(json.dumps(out, indent=1))
