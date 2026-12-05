#!/usr/bin/env python3
"""SIM_003 S13: Bode plot of T for idx 0 (all-low), idx 4 (worst PM found), idx 255, both loads."""
import sys, re, numpy as np
from rawac import read
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(2, 2, figsize=(14, 8), sharex=True)
for p in sys.argv[1:]:
    tag = p.split("/")[-1].replace("_SIM003.raw", "")
    for st, f, V in read(p):
        g = dict(re.findall(r"(\w+)=([\d.e+-]+)", st)); idx = int(float(g["idx"]))
        if idx not in (0, 255, 256, 511): continue
        for c, (o, fb) in enumerate((("v(vb2_1v0)", "v(fb2)"), ("v(vb3_1v8)", "v(fb3)"))):
            T = -V[o]/V[fb]; ph = np.degrees(np.unwrap(np.angle(T))); ph -= 360*np.round(ph[0]/360)
            ax[0, c].semilogx(f, 20*np.log10(np.abs(T)), lw=0.9, label=f"{tag} ld{g['ld']} idx{idx}"); ax[1, c].semilogx(f, ph, lw=0.9)
for c, t in enumerate(("Buck2 (VB2_1V0, 436.4 uF nominal incl. C27, C28)", "Buck3 (VB3_1V8, 303.8 uF nominal incl. C29)")):
    ax[0, c].set_title(f"Loop gain T, {t}"); ax[0, c].axhline(0, color="k", lw=0.6); ax[1, c].axhline(-135, color="r", lw=0.6); ax[1, c].axhline(-180, color="k", lw=0.6)
    ax[0, c].legend(fontsize=6); ax[1, c].set_xlabel("Hz"); [a.grid(True, which="both", alpha=0.3) for a in ax[:, c]]
ax[0, 0].set_ylabel("dB"); ax[1, 0].set_ylabel("deg (red: PM 45 deg line)")
fig.suptitle("S13 loop gain (Middlebrook injection, behavioural voltage-mode PI, NOT TI current mode) - LTspice 26.1.1 - SIM_003 rev 0.4 CD_005"); fig.tight_layout()
fig.savefig("../waveforms/S13_loopgain_SIM003.png", dpi=110)
