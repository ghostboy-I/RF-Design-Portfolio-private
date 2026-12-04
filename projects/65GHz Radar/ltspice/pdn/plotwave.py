#!/usr/bin/env python3
"""SIM_001: plot transient waveforms from an LTspice raw (stepped or not). Usage: plotwave.py <raw> <png> <t0> <t1> <step_indices,comma> node1 node2 ..."""
import sys, re, os, numpy as np
sys.path.insert(0, ".")
from rawfft import read_raw
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
raw, png, t0, t1, sidx = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]; nodes = sys.argv[6:]
t, V = read_raw(raw); br = [0] + list(np.where(np.diff(t) < 0)[0] + 1) + [len(t)]
steps = re.findall(r"^\.step (.+)$", open(raw.replace(".raw", ".log"), errors="replace").read(), re.M) or [""]
lims = {"vdd_1v0_rf": (0.95, 1.05), "vb2_1v0": (0.95, 1.05), "vdd_1v8_rf": (1.71, 1.90), "vdd_1v8_vco": (1.71, 1.90), "vdd_1v8_clk": (1.71, 1.90), "vdd_1v2": (1.14, 1.32), "vdd_3v3": (3.135, 3.465)}
fig, ax = plt.subplots(len(nodes), 1, figsize=(12, 2.6 * len(nodes)), sharex=True); ax = np.atleast_1d(ax)
for s in [int(x) for x in sidx.split(",")]:
    sl = slice(br[s], br[s + 1]); tt = t[sl]; m = (tt >= t0) & (tt <= t1)
    for j, n in enumerate(nodes):
        key = [k for k in V if k.lower() == n.lower()][0]
        if os.environ.get("GRID_NS"):  # resample on a uniform grid (drops zero-duration duplicate-timestamp solver points)
            tg = np.arange(t0, t1, float(os.environ["GRID_NS"]) * 1e-9); ax[j].plot(tg * 1e3, np.interp(tg, tt, V[key][sl]), lw=0.8, label=(steps[s] if s < len(steps) else "") + " (1 ns grid)")
        else:
            ax[j].plot(tt[m] * 1e3, V[key][sl][m], lw=0.8, label=steps[s] if s < len(steps) else "")
for j, n in enumerate(nodes):
    nn = n.lower().replace("v(", "").replace(")", "")
    if nn in lims:
        for y in lims[nn]: ax[j].axhline(y, color="r", lw=0.7, ls="--")
    ax[j].set_ylabel(n); ax[j].grid(alpha=0.3); ax[j].legend(fontsize=7, loc="lower right")
ax[-1].set_xlabel("ms"); fig.suptitle(f"{raw}  (LTspice 26.1.1, SIM_001 rev 0.3 pre-G3 exploratory; red dashed = REQ window)"); fig.tight_layout(); fig.savefig(png, dpi=100)
print("wrote", png)
