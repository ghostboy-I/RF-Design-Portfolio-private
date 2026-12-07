#!/usr/bin/env python3
"""SIM_007 S6-3: from start-up raws: VDD_1V0_RF peak before NRESET (<=1.12 V), max/min after (0.95-1.05), VDD_1V2 max (<=1.32) / min after,
NRESET margin, PGOOD (V(OK)) transitions after first rise (chatter), inrush. Plot per variant."""
import sys, json, re, numpy as np
from rawtr import read
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
out = []; fig, axs = plt.subplots(2, 2, figsize=(15, 9)); axs = axs.ravel()
for p in sys.argv[1:]:
    nm = re.search(r"SP73_(\w+?)_SIM007", p).group(1); ksf = re.search(r"_KS(\d+)_", p)
    for st, t, V in read(p):
        nr = V["v(nreset)"]; v = V["v(vdd_1v0_rf)"]; ok = V["v(ok)"] > 0.5
        k = int(np.argmax(nr > 1.57)) if (nr > 1.57).any() else len(t); tn = float(t[k]) if k < len(t) else None
        trans = np.where(ok[1:] != ok[:-1])[0]
        r = dict(case=nm, step=st, t_nrst_ms=tn and tn*1e3, v10_pre=float(v[:k].max()), v10_post_max=float(v[k:].max()) if tn else None,
                 v10_post_min=float(v[k:].min()) if tn else None, v12_max=float(V["v(vdd_1v2)"].max()), v12_post_min=float(V["v(vdd_1v2)"][k:].min()) if tn else None,
                 vb2_max=float(V["v(vb2_1v0)"].max()), ok_transitions=int(len(trans)), t_ok_first_ms=float(t[trans[0]+1]*1e3) if len(trans) else None,
                 il1=float(V["i(vam1)"][t < 19e-3].max()), il2=float(V["i(vam2)"][t < 19e-3].max()), il3=float(V["i(vam3)"][t < 19e-3].max()))
        tt = t >= 19e-3
        def below(x, th):
            m = (x < th) & tt; d = np.diff(t, append=t[-1]); return float((d*m).sum()*1e6)
        def mx_run(x):
            m = x & tt; best = cur = 0.0; d = np.diff(t, append=t[-1])
            for a, dd in zip(m, d):
                cur = cur + dd if a else 0.0; best = max(best, cur)
            return float(best*1e6)
        fb2 = V["v(fb_b2_s)"]; fb1 = V["v(fb_b1_s)"]
        r.update(fb2_min_post=float(fb2[tt].min()), fb1_min_post=float(fb1[tt].min()), fb2_max_post=float(fb2[tt].max()),
                 us_fb2_lt_0960=below(fb2, 0.96), us_fb2_lt_0971=below(fb2, 0.971), us_fb1_lt_1160=below(fb1, 1.16), us_fb1_lt_1171=below(fb1, 1.171),
                 run_us_fb2_lt_0960=mx_run(fb2 < 0.96), run_us_fb2_lt_0971=mx_run(fb2 < 0.971), run_us_fb1_lt_1171=mx_run(fb1 < 1.171),
                 run_us_ok_low=mx_run(V["v(ok)"] < 0.5), t_fb2_min_ms=float(t[tt][np.argmin(fb2[tt])]*1e3))
        r["pass"] = bool(tn and r["v10_pre"] <= 1.12 and r["v10_post_max"] <= 1.05 and r["v10_post_min"] >= 0.95 and r["v12_max"] <= 1.32
                         and r["ok_transitions"] == 1 and r["il1"] + 0.39 <= 1.84 and r["il2"] + 0.22 <= 3.76 and r["il3"] + 0.32 <= 3.36)
        out.append(r); print(json.dumps(r)); np.savez_compressed(p[:-4] + "_wave.npz", t=t[::5], v10=v[::5], v12=V["v(vdd_1v2)"][::5], fb2=V["v(fb_b2_s)"][::5], fb1=V["v(fb_b1_s)"][::5], nr=nr[::5], ok=V["v(ok)"][::5])
        ks = int(ksf.group(1)) if ksf else int(float(re.search(r"ks=([\d.]+)", st).group(1))); j = (0 if "maxC" in nm else 2) + (0 if ks == 1 else 1)
        axs[j].plot(t*1e3, v, lw=0.7, label=nm.split("_")[-1]); axs[j].set_title(f"VDD_1V0_RF start-up {'max C VIN 5.25 4.4k' if j < 2 else 'nominal VIN 4.75 3.8k'} KS {ks}")
for a in axs: a.axhline(1.12, color="r", lw=0.6); a.axhline(1.05, color="orange", lw=0.6); a.axhline(0.95, color="orange", lw=0.6); a.set_ylim(0.85, 1.15); a.set_xlim(3, 30); a.grid(alpha=.3); a.legend(fontsize=7); a.set_xlabel("ms")
fig.suptitle("S6-3 start-up, LTspice 26.1.1, SIM_007 rev 0.5-draft CD_014 (behavioural buck)"); fig.tight_layout(); fig.savefig("S63_startup_SIM007.png", dpi=90) if len(sys.argv) > 2 else None
json.dump(out, open((sys.argv[1][:-4] + "_s63.json") if len(sys.argv) == 2 else "S63_startup_SIM007.json", "w"), indent=0)
