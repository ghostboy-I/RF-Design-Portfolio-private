#!/usr/bin/env python3
"""SIM_005 S13-3 (from SIM_003 s13step.py): 1.0 V 0.1->2.0 A at 0.6 ms / release 0.9 ms; 1.2 V 0.3->1.0 A at 1.3 ms / release 1.6 ms (100 ns edges).
Per edge: deviation, overshoot beyond the value 100 us after the edge as % of the excursion, and number of extrema > 1 mV from that value (ring count)."""
import sys, json, numpy as np
from rawtr import read
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(2, 2, figsize=(14, 8)); res = []
for p in sys.argv[1:]:
    for st, t, V in read(p):
        for c, (node, t0, sgn) in enumerate((("v(vdd_1v0_rf)", 0.6e-3, -1), ("v(vdd_1v0_rf)", 0.9e-3, 1), ("v(vdd_1v2)", 1.3e-3, -1), ("v(vdd_1v2)", 1.6e-3, 1))):
            v = V[node]; m = (t >= t0) & (t < t0 + 100e-6); tt = t[m]; vv = v[m]; pre = float(np.interp(t0 - 1e-6, t, v)); ref = float(np.interp(t0 + 100e-6, t, v))
            k = int(np.argmin(vv) if sgn < 0 else np.argmax(vv)); ext = float(vv[k]); e = vv[k:]
            ex = [j for j in range(1, len(e)-1) if (e[j]-e[j-1])*(e[j+1]-e[j]) < 0 and abs(e[j]-ref) > 1e-3]
            osv = abs(e[ex[0]] - ref) if ex and np.sign(e[ex[0]]-ref) == -sgn else 0.0; rec = abs(ref - ext)
            r = dict(file=p.split("/")[-1][:-4], step=st, edge=["1V0 on", "1V0 off", "1V2 on", "1V2 off"][c], dev_mV=abs(ext-pre)*1e3, overshoot_pct=100*osv/max(rec, 1e-9), ring_extrema=len(ex))
            res.append(r); print(json.dumps(r))
            ax.ravel()[c].plot((tt - t0)*1e6, vv, lw=0.7, label=f"{r['file'][9:13]} {st}")
for a_, ttl in zip(ax.ravel(), ("VDD_1V0_RF 0.1->2.0 A", "VDD_1V0_RF 2.0->0.1 A", "VDD_1V2 0.3->1.0 A", "VDD_1V2 1.0->0.3 A")):
    a_.set_title(ttl + ", 100 ns"); a_.set_xlabel("us"); a_.grid(alpha=0.3); a_.legend(fontsize=5)
fig.suptitle("S13-3 steps - LTspice 26.1.1 - SIM_005 rev 0.4 CD_008 - averaged behavioural buck (not TI loop)"); fig.tight_layout(); fig.savefig("S13_step_SIM005.png", dpi=90)
json.dump(res, open("S13_step_SIM005.json", "w"), indent=0)
