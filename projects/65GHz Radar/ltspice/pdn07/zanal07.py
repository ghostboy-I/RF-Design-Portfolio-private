#!/usr/bin/env python3
"""SIM_005 S13-2 (from SIM_004 zanal06.py): closed-loop |Z| peak 1 kHz-1 MHz at VDD_1V0_RF (<= 16.7 mohm), VDD_1V8_RF (<= 90 mohm), VDD_1V2 (report)."""
import sys, re, json, numpy as np
from rawac import read
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
TGT = {"v(vdd_1v0_rf)": 16.7, "v(vdd_1v8_rf)": 90.0, "v(vdd_1v2)": None}
res = {}; fig, axs = plt.subplots(1, 3, figsize=(17, 5))
for p in sys.argv[1:]:
    tag = re.search(r"KS(\d+)", p).group(0); res[tag] = {}
    for st, f, V in read(p):
        K = int(float(dict(re.findall(r"(\w+)=([\d.e+-]+)", st))["k"])); m = f <= 1e6; row = {}
        for j, n in enumerate(TGT):
            z = np.abs(V[n])*1e3; k = int(np.argmax(z[m])); row[n] = (round(float(z[m][k]), 2), round(float(f[m][k]/1e3), 1)); axs[j].loglog(f, z, lw=0.8, label=f"{tag} K{K}")
        res[tag][K] = row
        print(f"{tag} K{K}: 1V0_RF {row['v(vdd_1v0_rf)']} | 1V8_RF {row['v(vdd_1v8_rf)']} | 1V2 {row['v(vdd_1v2)']}  (mohm, kHz)")
for j, (n, L) in enumerate(TGT.items()):
    if L: axs[j].axhline(L, color="r")
    axs[j].set_title(n); axs[j].grid(True, which="both", alpha=.3); axs[j].set_xlabel("Hz"); axs[j].set_ylabel("|Z| mohm")
axs[0].legend(fontsize=6, ncol=2); fig.suptitle("S13-2 closed-loop Zout - LTspice 26.1.1 - SIM_005 rev 0.4 CD_008 (behavioural loop)")
fig.tight_layout(); fig.savefig("S13_zout_SIM005.png", dpi=90); json.dump(res, open("S13_zout_SIM005.json", "w"), indent=1)
