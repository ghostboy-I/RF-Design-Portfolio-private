#!/usr/bin/env python3
"""SIM_005 S5-sw (from SIM_004): per switching run, min/max of each rail in the window, time of extremes, count of single-instant excursions
(sample deviating > 5 mV from the median of its +/-20-sample neighbourhood), zoom plots at 0.905 / 1.31 ms (SIM_003 spike times)."""
import sys, numpy as np
from rawtr import read
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
NODES = ["v(vdd_1v0_rf)", "v(vb2_1v0)", "v(vdd_1v8_rf)", "v(vdd_1v8_vco)", "v(vdd_1v8_clk)", "v(vdd_1v2)", "v(vdd_3v3)"]
fig, axs = plt.subplots(len(sys.argv)-1, 3, figsize=(15, 2.6*(len(sys.argv)-1)), squeeze=False)
for r, p in enumerate(sys.argv[1:]):
    tag = p.split("/")[-1].replace("_SIM005.raw", "")
    _, t, V = read(p)[0]; m = t >= 0.45e-3
    print(f"{tag}: points {len(t)}, min dt {np.diff(t[m]).min()*1e12:.1f} ps")
    for n in NODES:
        v = V[n][m]; tt = t[m]; i, j = v.argmin(), v.argmax()
        # isolated-sample spikes: deviation from a running median
        w = 20; pad = np.pad(v, w, mode="edge"); from numpy.lib.stride_tricks import sliding_window_view as sw
        med = np.median(sw(pad, 2*w+1), axis=1)[:len(v)]; d = v - med; ns = int((np.abs(d) > 5e-3).sum())
        ex = (tt < 0.895e-3) | (tt > 0.915e-3); ve = v[ex]
        print(f"  {n:16s} excl 0.895-0.915 ms: min {ve.min():.5f} max {ve.max():.5f}")
        print(f"  {n:16s} min {v[i]:.5f} @ {tt[i]*1e3:.5f} ms  max {v[j]:.5f} @ {tt[j]*1e3:.5f} ms  samples >5 mV off running median: {ns}")
    v = V["v(vdd_1v0_rf)"]
    axs[r][0].plot(t*1e3, v, lw=0.5); axs[r][0].set_title(f"{tag} VDD_1V0_RF"); axs[r][0].axhline(0.95, color="r"); axs[r][0].axhline(1.05, color="r")
    for c, tz in ((1, 0.905e-3), (2, 1.31e-3)):
        k = (t > tz-3e-6) & (t < tz+3e-6); axs[r][c].plot(t[k]*1e6, v[k], ".-", lw=0.5, ms=1.5); axs[r][c].set_title(f"zoom {tz*1e3} ms")
    for a in axs[r]: a.grid(alpha=.3)
fig.tight_layout(); fig.savefig(sys.argv[1].split("/")[-1].split("_")[0] + "_" + sys.argv[1].split("_")[1] + "_zoom_SIM005.png", dpi=80)
