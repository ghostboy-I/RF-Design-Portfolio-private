#!/usr/bin/env python3
"""SIM_005 (from SIM_002-004, Buck1 added) S13: loop gain T = -V(out)/V(fb) (Middlebrook voltage injection). PM at |T|=1, GM at phase -180 deg."""
import sys, json, numpy as np
from rawac import read
def margins(f, T):
    mag = 20*np.log10(np.abs(T)); ph = np.degrees(np.unwrap(np.angle(T)))
    ph = ph - 360*np.round(ph[0]/360)  # start near 0..-90 (integrator)
    r = {"fc": None, "PM": None, "GM": None, "f180": None}
    ks = np.where(np.sign(mag[:-1]) != np.sign(mag[1:]))[0]
    r["n_cross"] = int(len(ks))
    for k in ks:  # worst PM over all 0 dB crossings
        x = mag[k]/(mag[k]-mag[k+1]); pm = float(180 + ph[k] + x*(ph[k+1]-ph[k]))
        pm = (pm + 180) % 360 - 180
        if r["PM"] is None or pm < r["PM"]: r["PM"] = pm; r["fc"] = float(f[k]*(f[k+1]/f[k])**x)
    j = [i for i in np.where(((ph[:-1] + 180) % 360 - 180 > 0) != ((ph[1:] + 180) % 360 - 180 > 0))[0] if abs(((ph[i]) % 360) - 180) < 30]
    if len(j):
        j = max(j, key=lambda i: mag[i]); x = (ph[j]+180)/(ph[j]-ph[j+1]); r["f180"] = float(f[j]*(f[j+1]/f[j])**x); r["GM"] = float(-(mag[j] + x*(mag[j+1]-mag[j])))
    else:
        r["GM"] = float("inf"); r["min_phase_deg"] = float(ph.min())
    return r, mag, ph
if __name__ == "__main__":
    p = sys.argv[1]; res = []
    for st, f, V in read(p):
        row = {"step": st}
        OUT2 = "v(vdd_1v0_rf)" if "rsense" in p else "v(vb2_1v0)"
        for b, o, fb in (("B1", "v(vdd_1v2)", "v(fb1)"), ("B2", OUT2, "v(fb2)"), ("B3", "v(vb3_1v8)", "v(fb3)")):
            if o in V: row[b] = margins(f, -V[o]/V[fb])[0]
        res.append(row)
    json.dump(res, open(p[:-4] + "_margins.json", "w"), indent=0)
    for b in ("B1", "B2", "B3"):
        pm = [r[b]["PM"] for r in res if r[b]["PM"] is not None]; gm = [r[b]["GM"] for r in res]; fc = [r[b]["fc"] for r in res if r[b]["fc"]]
        worst = min(res, key=lambda r: r[b]["PM"] if r[b]["PM"] is not None else -999)
        ncr = max(r[b]["n_cross"] for r in res); print(f"{b}: max 0dB crossings {ncr}; n={len(res)} PM min {min(pm):.1f} max {max(pm):.1f} deg | GM min {min(gm):.1f} dB | fc {min(fc)/1e3:.1f}-{max(fc)/1e3:.1f} kHz | worst PM step: {worst['step']} -> {worst[b]}")
