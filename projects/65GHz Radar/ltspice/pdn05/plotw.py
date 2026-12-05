#!/usr/bin/env python3
"""SIM_002 waveform plot: plotw.py <raw> <png> <t0> <t1> node1,node2,... [step-index list]"""
import sys, numpy as np
from rawtr import read
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
raw, png, t0, t1, nodes = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5].lower().split(",")
sel = [int(x) for x in sys.argv[6].split(",")] if len(sys.argv) > 6 else None
R = read(raw); fig, ax = plt.subplots(len(nodes), 1, figsize=(12, 2.4*len(nodes)), sharex=True); ax = np.atleast_1d(ax)
for i, (st, t, V) in enumerate(R):
    if sel and i not in sel: continue
    m = (t >= t0) & (t <= t1)
    for a_, n in zip(ax, nodes): a_.plot(t[m]*1e3, V[n][m], lw=0.7, label=st)
for a_, n in zip(ax, nodes): a_.set_ylabel(n, fontsize=8); a_.grid(alpha=0.3)
ax[0].legend(fontsize=6); ax[-1].set_xlabel("ms"); fig.suptitle(raw.split("/")[-1] + " - LTspice 26.1.1 - SIM_003 rev 0.4 CD_005"); fig.tight_layout(); fig.savefig(png, dpi=100)
