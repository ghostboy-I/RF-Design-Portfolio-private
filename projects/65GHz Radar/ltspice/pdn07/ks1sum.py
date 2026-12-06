#!/usr/bin/env python3
"""S7-KS1 summary split by VSM (j0) and the new ceramic-ESR x2 + DCR x1.3 bit (j6)."""
import json, sys
for pre in sys.argv[1:]:
    d = json.load(open(pre.rstrip("_") + "_summary.json")); R = {int(k): v for k, v in d["rows"].items()}
    print(f"{pre}: n={len(R)} missing={d['missing'][:10]}")
    for lab, f in (("j6=0", lambda j: not (j >> 6) & 1), ("j6=1 (ESRx2,DCRx1.3)", lambda j: (j >> 6) & 1), ("VSM0.98", lambda j: not j & 1), ("VSM1.02", lambda j: j & 1)):
        S = {j: r for j, r in R.items() if f(j)}
        if not S: continue
        w10 = min(S, key=lambda j: S[j]["v10_min"]); w12 = min(S, key=lambda j: S[j]["v12_min"])
        print(f"  {lab:22s} n={len(S)} 1V0 min {S[w10]['v10_min']:.5f} (J{w10}) <0.955: {sum(1 for r in S.values() if r['v10_min'] < 0.955)} <0.95: {sum(1 for r in S.values() if r['v10_min'] < 0.95)} | "
              f"1V2 min {S[w12]['v12_min']:.5f} (J{w12}) <1.14: {sum(1 for r in S.values() if r['v12_min'] < 1.14)} | 1V0 max {max(r['v10_max'] for r in S.values()):.5f} | VCO min {min(r['vco_min'] for r in S.values()):.5f}")
