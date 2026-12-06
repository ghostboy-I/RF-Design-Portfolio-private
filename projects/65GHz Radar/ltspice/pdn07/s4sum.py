import json, glob, numpy as np
rs = []
for p in sorted(glob.glob("S4_rows_*.json")): rs += json.load(open(p))
rs = list({r["idx"]: r for r in rs}.values())
lim = {"1V0_pk_dB": 6, "1V8_pk_dB": 6, "1V0_H4M": -41.3, "1V8_H4M": -43.1, "1V0_H3.6M": -41.3, "1V0_H4.4M": -41.3, "1V8_H3.6M": -43.1, "1V8_H4.4M": -43.1, "VCO_RF_pk_dB": 6, "CLK_RF_pk_dB": 6}
o = {"n": len(rs)}; print(f"n={len(rs)} corners")
for k in rs[0]:
    if k == "idx": continue
    a = np.array([r[k] for r in rs]); o[k] = {"min": float(a.min()), "max": float(a.max()), "argmax_idx": int(rs[int(a.argmax())]["idx"]), "argmin_idx": int(rs[int(a.argmin())]["idx"])}
    L = lim.get(k); print(f"  {k:14s} min {a.min():9.2f} (idx {o[k]['argmin_idx']}) max {a.max():9.2f} (idx {o[k]['argmax_idx']})" + ("" if L is None else (" PASS" if a.max() <= L else f" FAIL(limit {L})")))
json.dump(o, open("S4_ac_SIM005_summary.json", "w"), indent=1)
