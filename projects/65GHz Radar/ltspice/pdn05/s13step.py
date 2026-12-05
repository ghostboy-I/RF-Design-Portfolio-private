#!/usr/bin/env python3
"""SIM_003 (from SIM_002) S13-3: 0.1 -> 2.0 A (100 ns) step at VDD_1V0_RF at 0.6 ms, release at 0.9 ms. Droop, overshoot (vs droop), ring cycles
(number of crossings of the final value +/-1 mV band after the extremum / 2), settling to +/-1 mV."""
import sys, numpy as np
from rawtr import read
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 2, figsize=(14, 5))
for st, t, V in read(sys.argv[1]):
    v = V["v(vdd_1v0_rf)"]
    for c, (t0, t1, sgn) in enumerate(((0.6e-3, 0.9e-3, -1), (0.9e-3, 1.2e-3, 1))):
        m = (t >= t0) & (t < t0 + 100e-6); tt = t[m]; vv = v[m]; pre = np.interp(t0 - 1e-6, t, v)
        ref = np.interp(t0 + 100e-6, t, v)  # value 100 us after the step (slow integrator tail excluded)
        k = np.argmin(vv) if sgn < 0 else np.argmax(vv); ext = vv[k]; dev = abs(ext - pre)
        # extrema after the first one
        e = vv[k:]; ex = [j for j in range(1, len(e)-1) if (e[j]-e[j-1])*(e[j+1]-e[j]) < 0]
        ex = [j for j in ex if abs(e[j] - ref) > 1e-3]
        osv = 0.0
        if ex: j = ex[0]; osv = abs(e[j] - ref) if np.sign(e[j]-ref) == -sgn else 0.0
        rec = abs(ref - ext)
        print(f"{st} {'load-on ' if sgn<0 else 'load-off'}: pre {pre:.4f} extreme {ext:.4f} (dev {dev*1e3:.1f} mV) value@100us {ref:.4f}; overshoot beyond @100us value {osv*1e3:.2f} mV = {100*osv/max(rec,1e-9):.0f} % of the excursion; extrema >1 mV from @100us after first extreme: {len(ex)}")
        ax[c].plot((tt - t0)*1e6, vv, lw=0.8, label=st)
for a_, ttl in zip(ax, ("0.1 -> 2.0 A, 100 ns", "2.0 -> 0.1 A, 100 ns")):
    a_.set_xlim(0, 100); a_.set_title(f"S13-3 VDD_1V0_RF, {ttl}"); a_.set_xlabel("us"); a_.grid(alpha=0.3); a_.legend(fontsize=6)
fig.suptitle("S13_step_SIM003 - LTspice 26.1.1 - SIM_003 rev 0.4 CD_005 - averaged behavioural buck (not TI loop)"); fig.tight_layout(); fig.savefig("../waveforms/S13_step_SIM003.png", dpi=110)
