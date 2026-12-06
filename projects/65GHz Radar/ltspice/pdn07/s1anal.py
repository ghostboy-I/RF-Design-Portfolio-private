#!/usr/bin/env python3
"""SIM_005 S1: from raw (30 ms start-up) per step: VDD_1V0_RF peak before NRESET (V(NRESET) < 1.57 V) and max/min after; VDD_1V2 max;
inrush peaks IL0-IL3. Cross-checks the .meas values. Limits: 1V0 <= 1.12 V before, 0.95-1.05 V after; 1V2 <= 1.32 V; IL1+0.39 <= 1.84, IL2+0.22 <= 3.76, IL3+0.32 <= 3.36 A."""
import sys, json, numpy as np
from rawtr import read
out = []
for p in sys.argv[1:]:
    for st, t, V in read(p):
        nr = V["v(nreset)"]; v = V["v(vdd_1v0_rf)"]; k = np.argmax(nr > 1.57) if (nr > 1.57).any() else len(t)
        tn = float(t[k]) if k < len(t) else None
        m19 = t < 19e-3
        r = dict(file=p.split("/")[-1], step=st, t_nrst_ms=tn and tn*1e3, v10_pre=float(v[:k].max()), v10_post_max=float(v[k:].max()) if k < len(t) else None,
                 v10_post_min=float(v[k:].min()) if k < len(t) else None, v12_max=float(V["v(vdd_1v2)"].max()),
                 il0=float(V["i(vam0)"][m19].max()), il1=float(V["i(vam1)"][m19].max()), il2=float(V["i(vam2)"][m19].max()), il3=float(V["i(vam3)"][m19].max()))
        r["pass"] = bool(r["v10_pre"] <= 1.12 and r["v10_post_max"] is not None and r["v10_post_max"] <= 1.05 and r["v10_post_min"] >= 0.95 and r["v12_max"] <= 1.32
                         and r["il1"] + 0.39 <= 1.84 and r["il2"] + 0.22 <= 3.76 and r["il3"] + 0.32 <= 3.36)
        out.append(r); print(json.dumps(r))
json.dump(out, open("S1_SIM005_raw.json" if len(sys.argv) > 2 else sys.argv[1].replace(".raw", "_s1.json"), "w"), indent=0)
