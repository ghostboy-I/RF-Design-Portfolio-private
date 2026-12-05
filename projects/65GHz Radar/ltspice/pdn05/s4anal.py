#!/usr/bin/env python3
"""SIM_003 S4 (from SIM_002 s4anal.py): filter transfer (MODE 0) and pin impedance (MODE 1), 512-corner factorial."""
import sys, re, json, numpy as np
from rawac import read
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
p = sys.argv[1]; db = lambda x: 20*np.log10(np.abs(x)); rs = []; plots = []
for st, f, V in read(p):
    g = dict(re.findall(r"(\w+)=([\d.e+-]+)", st)); mode = int(float(g["mode"])); idx = int(float(g["idx"]))
    if mode != 0: continue
    lo = f < 1e6; r = {"idx": idx}
    for n, k in (("v(vdd_1v0_rf)", "1V0"), ("v(vdd_1v8_rf)", "1V8")):
        h = db(V[n]); r[k+"_pk_dB"] = float(h[lo].max()); r[k+"_fpk"] = float(f[lo][np.argmax(h[lo])])
        for fx in (3.6e6, 4e6, 4.4e6): r[f"{k}_H{fx/1e6:g}M"] = float(np.interp(fx, f, h))
    for n, k in (("v(vdd_1v8_vco)", "VCO"), ("v(vdd_1v8_clk)", "CLK")):
        rr = db(V[n]/V["v(vdd_1v8_rf)"]); r[k+"_RF_pk_dB"] = float(rr[lo].max())
    rs.append(r)
    if idx in (0, 511, 2, 509, 255): plots.append((idx, f, V))
lim = {"1V0_pk_dB": 6, "1V8_pk_dB": 6, "1V0_H4M": -41.3, "1V8_H4M": -43.1, "1V0_H3.6M": -41.3, "1V0_H4.4M": -41.3, "1V8_H3.6M": -43.1, "1V8_H4.4M": -43.1, "VCO_RF_pk_dB": 6, "CLK_RF_pk_dB": 6}
o = {}; print(f"n={len(rs)} corners")
for k in rs[0]:
    if k == "idx": continue
    a = np.array([r[k] for r in rs]); o[k] = {"min": float(a.min()), "max": float(a.max()), "argmax_idx": int(rs[int(a.argmax())]["idx"]), "argmin_idx": int(rs[int(a.argmin())]["idx"])}
    L = lim.get(k); flag = "" if L is None else (" PASS" if o[k]["max"] <= L else f" FAIL(limit {L})")
    print(f"  {k:14s} min {o[k]['min']:9.2f} (idx {o[k]['argmin_idx']}) max {o[k]['max']:9.2f} (idx {o[k]['argmax_idx']}){flag}")
json.dump(o, open(p[:-4] + "_summary.json", "w"), indent=1)
fig, ax = plt.subplots(1, 2, figsize=(14, 5))
for idx, f, V in plots:
    ax[0].semilogx(f, db(V["v(vdd_1v0_rf)"]), lw=1, label=f"idx{idx}"); ax[1].semilogx(f, db(V["v(vdd_1v8_rf)"]), lw=1, label=f"idx{idx}")
for a_, l in zip(ax, (-41.3, -43.1)):
    a_.axhline(l, color="r", lw=0.7); a_.axhline(6, color="k", lw=0.5, ls="--"); a_.grid(True, which="both", alpha=0.3); a_.legend(fontsize=7); a_.set_xlabel("Hz"); a_.set_ylabel("dB")
ax[0].set_title("H(f) VDD_1V0_RF / buck node (ideal + 3 mohm)"); ax[1].set_title("H(f) VDD_1V8_RF")
fig.suptitle("S4_ac_fac_SIM003 - LTspice 26.1.1 - SIM_003 rev 0.4 CD_005, 512 corners"); fig.tight_layout(); fig.savefig("../waveforms/S4_ac_SIM003.png", dpi=110)
