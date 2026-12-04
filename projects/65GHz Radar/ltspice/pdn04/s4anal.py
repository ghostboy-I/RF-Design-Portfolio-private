#!/usr/bin/env python3
"""SIM_002 S4: filter transfer (MODE 0) and pin impedance (MODE 1) over the 256-corner factorial, baseline (V40=0) and L5 40 nH variant (V40=1)."""
import sys, re, json, numpy as np
from rawac import read
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
p = sys.argv[1]; R = read(p); db = lambda x: 20*np.log10(np.abs(x))
res = {0: [], 1: []}; plots = []
for st, f, V in R:
    g = dict(re.findall(r"(\w+)=([\d.e+-]+)", st)); v40 = int(float(g["v40"])); mode = int(float(g["mode"])); idx = int(float(g["idx"]))
    lo = f < 1e6
    if mode == 0:
        r = {"idx": idx}
        for n, k in (("v(vdd_1v0_rf)", "1V0"), ("v(vdd_1v8_rf)", "1V8")):
            h = V[n]; r[k+"_pk_dB"] = float(db(h[lo]).max()); r[k+"_fpk"] = float(f[lo][np.argmax(db(h[lo]))])
            for fx in (3.6e6, 4e6, 4.4e6): r[f"{k}_H{fx/1e6:g}M"] = float(np.interp(fx, f, db(h)))
        for n, k in (("v(vdd_1v8_vco)", "VCO"), ("v(vdd_1v8_clk)", "CLK")):
            rr = db(V[n]/V["v(vdd_1v8_rf)"]); r[k+"_RF_pk_dB"] = float(rr[lo].max()); r[k+"_RF_269k"] = float(np.interp(269.4e3, f, rr))
        res[v40].append(r)
        if idx in (0, 255, 2, 253): plots.append((v40, idx, f, V))
lim = {"1V0_pk_dB": ("max", 6), "1V8_pk_dB": ("max", 6), "1V0_H4M": ("max", -41.3), "1V8_H4M": ("max", -43.1), "VCO_RF_pk_dB": ("max", 6), "CLK_RF_pk_dB": ("max", 6)}
out = {}
for v40 in (0, 1):
    rs = res[v40]; o = {}
    for k in rs[0]:
        if k == "idx": continue
        a = np.array([r[k] for r in rs]); o[k] = {"nom": float(a[[r["idx"] for r in rs].index(0)]), "min": float(a.min()), "max": float(a.max()), "argmax_idx": int(rs[int(a.argmax())]["idx"]), "argmin_idx": int(rs[int(a.argmin())]["idx"])}
    out["L5_40n" if v40 else "L5_33n"] = o
    print(f"=== V40={v40} ({'L5 40n/0.78m variant' if v40 else 'baseline 33n'}) n={len(rs)}")
    for k, v in o.items():
        L = lim.get(k); flag = "" if not L else (" PASS" if v["max"] <= L[1] else f" FAIL(limit {L[1]})")
        print(f"  {k:14s} nom {v['nom']:8.2f} min {v['min']:8.2f} (idx {v['argmin_idx']}) max {v['max']:8.2f} (idx {v['argmax_idx']}){flag}")
json.dump(out, open(p[:-4] + "_summary.json", "w"), indent=1)
fig, ax = plt.subplots(1, 2, figsize=(14, 5))
for v40, idx, f, V in plots:
    ax[0].semilogx(f, db(V["v(vdd_1v0_rf)"]), lw=1, label=f"1V0 L5 {'40n' if v40 else '33n'} idx{idx}")
    ax[1].semilogx(f, db(V["v(vdd_1v8_rf)"]), lw=1, label=f"1V8 idx{idx}" if v40 == 0 else None)
for a_, l in zip(ax, (-41.3, -43.1)):
    a_.axhline(l, color="r", lw=0.7); a_.axhline(6, color="k", lw=0.5, ls="--"); a_.grid(True, which="both", alpha=0.3); a_.legend(fontsize=7); a_.set_xlabel("Hz"); a_.set_ylabel("dB")
ax[0].set_title("H(f) VDD_1V0_RF / buck node (ideal + 3 mohm)"); ax[1].set_title("H(f) VDD_1V8_RF")
fig.suptitle("S4_ac_fac_rev0.4 - LTspice 26.1.1 - SIM_002 (idx 0 = all-low corner incl. VSM 0.98, CS 0.8, L x0.8; idx 255 = all-high)"); fig.tight_layout(); fig.savefig("../waveforms/S4_ac_rev0.4.png", dpi=110)
