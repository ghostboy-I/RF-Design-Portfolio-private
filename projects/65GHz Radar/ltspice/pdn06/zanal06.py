#!/usr/bin/env python3
"""SIM_004 S13-2: closed-loop |Z| at VDD_1V0_RF (<= 16.7 mohm) and VDD_1V8_RF (<= 90 mohm), 1 kHz-1 MHz, per K corner."""
import sys, re, json, numpy as np
from rawac import read
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
TGT = {"v(vdd_1v0_rf)": 16.7, "v(vdd_1v8_rf)": 90.0}
LAB = {8: "nominal", 9: "nominal, RPCB10 1.0 mohm"}
for K in range(8): LAB[K] = f"polyESR {25 if K&1 else 10} mohm, L5 x{1.2 if K&2 else 0.8}, ceramic C x{1.0 if K&4 else 0.8}"
res = {}
fig, axs = plt.subplots(1, 2, figsize=(13, 5))
for p in sys.argv[1:]:
    tag = re.search(r"KS(\d+)", p).group(0); res[tag] = {}
    for st, f, V in read(p):
        K = int(float(dict(re.findall(r"(\w+)=([\d.e+-]+)", st))["k"])); m = f <= 1e6; row = {}
        for j, (n, L) in enumerate(TGT.items()):
            z = np.abs(V[n])*1e3; k = int(np.argmax(z[m])); row[n] = (round(float(z[m][k]), 2), round(float(f[m][k]/1e3), 1))
            axs[j].loglog(f, z, lw=0.8, label=f"{tag} K{K}")
        res[tag][K] = row
        print(f"{tag} K{K} ({LAB[K]}): 1V0_RF peak {row['v(vdd_1v0_rf)'][0]:.2f} mohm @ {row['v(vdd_1v0_rf)'][1]} kHz {'PASS' if row['v(vdd_1v0_rf)'][0] <= 16.7 else 'EXCEEDS'} | 1V8_RF {row['v(vdd_1v8_rf)'][0]:.1f} mohm @ {row['v(vdd_1v8_rf)'][1]} kHz {'PASS' if row['v(vdd_1v8_rf)'][0] <= 90 else 'EXCEEDS'}")
for j, (n, L) in enumerate(TGT.items()):
    axs[j].axhline(L, color="r"); axs[j].set_title(n); axs[j].grid(True, which="both", alpha=.3); axs[j].set_xlabel("Hz"); axs[j].set_ylabel("|Z| mohm")
axs[0].legend(fontsize=6, ncol=2); fig.suptitle("S13-2 closed-loop Zout, corners - LTspice 26.1.1 - SIM_004 rev 0.4 CD_007 (behavioural loop)")
fig.tight_layout(); fig.savefig("S13_zout_SIM004.png", dpi=100); json.dump(res, open("S13_zout_SIM004.json", "w"), indent=1)
