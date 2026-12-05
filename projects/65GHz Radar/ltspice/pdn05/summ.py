#!/usr/bin/env python3
"""SIM_003 (copied from SIM_002): summarise load-step style logs (single or multiple) against REQ-014 windows."""
import sys
from meas import parse
LIM = {"v10_min": (">=", 0.95), "v10_max": ("<=", 1.05), "v18_min": (">=", 1.71), "v18_max": ("<=", 1.90), "vco_min": (">=", 1.71),
       "vco_max": ("<=", 1.90), "clk_min": (">=", 1.71), "clk_max": ("<=", 1.90), "v12_min": (">=", 1.14), "v12_max": ("<=", 1.32),
       "v33_min": (">=", 3.135), "v33_max": ("<=", 3.465), "vin5_min": (">=", 2.8)}
agg = {}; steps_all = []
for log in sys.argv[1:]:
    st, M = parse(log); off = len(steps_all); steps_all += st or [log]
    for k, v in M.items():
        for i, x in enumerate(v):
            if x is None: continue
            a = agg.setdefault(k, [None, None, None, None])
            if a[0] is None or x < a[0]: a[0], a[2] = x, (st[i] if st else log)
            if a[1] is None or x > a[1]: a[1], a[3] = x, (st[i] if st else log)
print(f"logs {len(sys.argv)-1}, steps {len(steps_all)}")
for k, (mn, mx, smn, smx) in agg.items():
    L = LIM.get(k); res = ""
    if L: v = mn if L[0] == ">=" else mx; ok = v >= L[1] if L[0] == ">=" else v <= L[1]; res = f"{'PASS' if ok else 'FAIL'} (limit {L[0]} {L[1]}, margin {abs(v-L[1])*1e3:.1f} mV)"
    print(f"{k:14s} min {mn:.5g} max {mx:.5g} {res}" + (f"  | worst@ {smn if (L and L[0]=='>=') else smx}" if L else ""))
