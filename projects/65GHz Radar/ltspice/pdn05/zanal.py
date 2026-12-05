#!/usr/bin/env python3
"""SIM_003 S13-2: closed-loop |Z| vs CD_005 absolute targets over 1 kHz-1 MHz: VDD_1V0_RF <= 16.7 mohm, VDD_1V8_RF <= 90 mohm. VB2/VB3 report only."""
import sys, re, numpy as np
from rawac import read
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
TGT = {"v(vdd_1v0_rf)": 16.7, "v(vdd_1v8_rf)": 90.0}
fig, ax = plt.subplots(figsize=(10, 5))
for p in sys.argv[1:]:
    tag = p.split("/")[-1].replace("_SIM003.raw", "")
    for st, f, V in read(p):
        P = int(float(dict(re.findall(r"(\w+)=([\d.e+-]+)", st))["p"])); m = f <= 1e6
        for n in (["v(vb2_1v0)", "v(vb3_1v8)"] if P == 0 else ["v(vdd_1v0_rf)", "v(vdd_1v8_rf)"]):
            z = np.abs(V[n])*1e3; k = int(np.argmax(z[m])); L = TGT.get(n); fx = f[m][z[m] > L] if L else []
            res = "" if L is None else (f"PASS (<= {L})" if z[m].max() <= L else f"EXCEEDS {L} mohm from {fx.min()/1e3:.1f} to {fx.max()/1e3:.1f} kHz")
            print(f"{tag} {n}: |Z(1k)| {z[0]:.2f} mohm, peak(1k-1M) {z[m][k]:.2f} mohm @ {f[m][k]/1e3:.1f} kHz {res}")
            ax.loglog(f, z, lw=1, label=f"{tag} {n}")
for L in TGT.values(): ax.axhline(L, color="r", lw=0.7)
ax.axvline(1e6, color="k", lw=0.5, ls="--"); ax.grid(True, which="both", alpha=0.3); ax.legend(fontsize=7); ax.set_xlabel("Hz"); ax.set_ylabel("|Z| mohm")
ax.set_title("S13-2 closed-loop Zout, nominal - LTspice 26.1.1 - SIM_003 rev 0.4 CD_005 (behavioural loop)"); fig.tight_layout(); fig.savefig("../waveforms/S13_zout_SIM003.png", dpi=110)
