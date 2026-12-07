#!/usr/bin/env python3
"""SIM_007 figures: S73 start-up (from SP73_*_wave.npz), S71 corners (S71_SIM007_summary.json), S75 Zout (SP75_*_z.npz)."""
import json, numpy as np, glob, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(2, 2, figsize=(15, 9)); ax = ax.ravel()
for f in sorted(glob.glob("SP73_*_wave.npz")):
    d = np.load(f); lab = f[len("SP73_"):f.index("_SIM007")]; t = d["t"]*1e3
    ax[0].plot(t, d["v10"], lw=.7, label=lab); ax[1].plot(t, d["fb2"], lw=.8, label=lab); ax[2].plot(t, d["nr"], lw=.8, label=lab); ax[3].plot(t, d["ok"], lw=.8, label=lab)
ax[0].set_ylim(.9, 1.1); ax[0].axhline(1.12, c="r"); ax[0].axhline(1.05, c="orange"); ax[0].axhline(.95, c="orange"); ax[0].set_title("VDD_1V0_RF start-up")
ax[1].set_xlim(20.15, 20.40); ax[1].set_ylim(.95, 1.03); ax[1].axhline(.96, c="r", label="UV typ 0.960"); ax[1].axhline(.971, c="m", ls="--", label="UV worst 0.971"); ax[1].set_title("FB_B2_S at first chirp burst (20.2 ms)")
ax[2].set_title("NRESET"); ax[3].set_title("model PGOOD window V(OK)"); ax[3].set_xlim(19.9, 20.6)
for a in ax: a.grid(alpha=.3); a.legend(fontsize=7); a.set_xlabel("ms")
fig.suptitle("S7-3 start-up Vb, LTspice 26.1.1, SIM_007 rev 0.5-draft CD_014 (behavioural buck)"); fig.tight_layout(); fig.savefig("S73_startup_Vb_SIM007.png", dpi=90)
d = json.load(open("S71_SIM007_summary.json")); fig, ax = plt.subplots(1, 3, figsize=(17, 5))
for ks, m in (("KS1", "o"), ("KS10", "s")):
    R = d[ks]["rows"]; J = sorted(R, key=int); x = [int(j) for j in J]
    ax[0].plot(x, [R[j]["v10_min"] for j in J], m, label=ks); ax[1].plot(x, [R[j]["fb2_min"] for j in J], m, label=ks)
    ax[2].plot(x, [R[j]["tlo_fb2_0960"]*1e6 for j in J], m, label=ks+" <0.960"); ax[2].plot(x, [R[j]["tlo_fb2_0971"]*1e6 for j in J], m, mfc="none", label=ks+" <0.971")
ax[0].axhline(.95, c="r"); ax[0].axhline(.955, c="orange"); ax[0].set_title("VDD_1V0_RF min (stim i, VIN 4.75)"); ax[1].axhline(.96, c="r"); ax[1].axhline(.971, c="m", ls="--"); ax[1].set_title("FB_B2_S min")
ax[2].axhline(10, c="r", label="deglitch max 10 us"); ax[2].set_title("FB_B2_S time below UV threshold (us)")
for a in ax: a.grid(alpha=.3); a.legend(fontsize=7); a.set_xlabel("corner J")
fig.suptitle("S7-1 64-corner KS1 (+8 KS10), Vb, LTspice 26.1.1, SIM_007"); fig.tight_layout(); fig.savefig("S71_corners_Vb_SIM007.png", dpi=90)
fig, ax = plt.subplots(2, 3, figsize=(17, 9))
for f in sorted(glob.glob("SP75_*_z.npz")):
    d = np.load(f); r = 0 if "_KS10_" in f else 1; lab = f.split("_")[4]
    for j, n in enumerate(("vdd_1v0_rf", "vdd_1v8_rf", "vdd_1v2")): ax[r][j].loglog(d["f"], d[n]*1e3, lw=.8, label=lab); ax[r][j].set_title(f"{n} KS {10 if r == 0 else 1}")
ax[0][0].axhline(16.7, c="r"); ax[0][1].axhline(90, c="r")
for a in ax.ravel(): a.grid(True, which="both", alpha=.3); a.legend(fontsize=7); a.set_xlabel("Hz"); a.set_ylabel("|Z| mohm")
fig.suptitle("S7-5 Zout Vb, LTspice 26.1.1, SIM_007"); fig.tight_layout(); fig.savefig("S75_zout_Vb_SIM007.png", dpi=90)
