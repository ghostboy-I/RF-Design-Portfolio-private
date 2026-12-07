#!/usr/bin/env python3
"""SIM_006 S6-2: loop gain T = -V(return side)/V(buck fb pin), Middlebrook voltage injection between FB_Bx_S and the BUCK fb pin (Buck1/2);
Buck3 at the buck node as SIM_005. PM at |T|=1 (worst over all 0 dB crossings), GM at -180 deg (lgcore.margins = SIM_005 lganal07)."""
import sys, json
from rawac import read
from lgcore import margins
p = sys.argv[1]; res = []
for st, f, V in read(p):
    row = {"step": st}
    for b, o, fb in (("B1", "v(fb_b1_s)", "v(fb1)"), ("B2", "v(fb_b2_s)", "v(fb2)"), ("B3", "v(vb3_1v8)", "v(fb3)")):
        row[b] = margins(f, -V[o]/V[fb])[0]
    res.append(row)
json.dump(res, open(p[:-4] + "_margins.json", "w"), indent=0)
for b in ("B1", "B2", "B3"):
    pm = [r[b]["PM"] for r in res if r[b]["PM"] is not None]; gm = [r[b]["GM"] for r in res]; fc = [r[b]["fc"] for r in res if r[b]["fc"]]
    worst = min(res, key=lambda r: r[b]["PM"] if r[b]["PM"] is not None else -999)
    print(f"{b}: n={len(res)} maxcross {max(r[b]['n_cross'] for r in res)} PM {min(pm):.1f}-{max(pm):.1f} deg | GM min {min(gm):.1f} dB | fc {min(fc)/1e3:.1f}-{max(fc)/1e3:.1f} kHz | worst {worst['step']}")
