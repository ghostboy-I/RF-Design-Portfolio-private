#!/usr/bin/env python3
"""SIM_006 S6-5 (SIM_005 zanal07 method): closed-loop |Z| peak 1 kHz-1 MHz at VDD_1V0_RF (<= 16.7 mohm KS 10), VDD_1V8_RF (<= 90), VDD_1V2 (report)."""
import sys, re, json, numpy as np
from rawac import read
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
N = ["v(vdd_1v0_rf)", "v(vdd_1v8_rf)", "v(vdd_1v2)"]; res = {}
fig, axs = plt.subplots(2, 3, figsize=(17, 9))
for p in sys.argv[1:]:
    var = re.search(r"zout_(\w+?)_SIM006", p).group(1)
    for st, f, V in read(p):
        d = dict(re.findall(r"(\w+)=([\d.e+-]+)", st)); ks = int(float(d["ks"])); K = int(float(d["k"])); m = f <= 1e6; row = {}
        for j, n in enumerate(N):
            z = np.abs(V[n])*1e3; k = int(np.argmax(z[m])); row[n] = (round(float(z[m][k]), 2), round(float(f[m][k]/1e3), 1))
            if K == 8: axs[0 if ks == 10 else 1][j].loglog(f, z, lw=0.9, label=var)
        res.setdefault(var, {}).setdefault(f"KS{ks}", {})[K] = row
for v, d in res.items():
    for ks, R in d.items():
        a = {n: (min(r[n][0] for r in R.values()), max(r[n][0] for r in R.values())) for n in N}
        print(f"{v:4s} {ks:4s} nom 1V0 {R[8][N[0]]} 1V2 {R[8][N[2]]} K9(0.3nH) 1V0 {R[9][N[0]]} 1V2 {R[9][N[2]]} | range 1V0 {a[N[0]]} 1V8 {a[N[1]]} 1V2 {a[N[2]]}")
for r, ks in enumerate((10, 1)):
    for j, n in enumerate(N):
        axs[r][j].set_title(f"{n} KS {ks} (nominal K8)"); axs[r][j].grid(True, which="both", alpha=.3); axs[r][j].set_xlabel("Hz"); axs[r][j].set_ylabel("|Z| mohm"); axs[r][j].legend(fontsize=7)
axs[0][0].axhline(16.7, color="r"); axs[0][1].axhline(90, color="r")
fig.suptitle("S6-5 closed-loop Zout per variant - LTspice 26.1.1 - SIM_006 rev 0.5-draft CD_014 (behavioural loop)"); fig.tight_layout(); fig.savefig("S65_zout_SIM006.png", dpi=90)
json.dump(res, open("S65_zout_SIM006.json", "w"), indent=1)
