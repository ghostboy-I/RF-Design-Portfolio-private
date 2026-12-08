#!/usr/bin/env python3
"""SIM_010 summary of *_SIM010.log (.meas only) -> S9_SIM010_summary.json. A meas that LTspice reports as failed is absent (None).
Crossing times below 1 us are the uic t=0 artefact of RISE=LAST (NRESET .ic 3.3 V) and are treated as 'no event'."""
import re, json, glob, sys
from pathlib import Path
H = Path(__file__).parent
def meas(p):
    s = p.read_bytes().decode("utf-8", "replace").replace("\x00", "")
    if "Total elapsed" not in s: return None
    if "Simulation Failed" in s: return {"_ver": s.splitlines()[0].strip(), "_failed": " ".join(l for l in s.splitlines() if "Convergence Failure" in l or "Failed" in l)}
    d = {"_ver": s.splitlines()[0].strip()}
    for ln in s.splitlines():
        m = re.match(r"^(\w+): .*?=\s*([-\d.eE+]+)(?: FROM| AT| at|$)", ln)
        if m: d[m.group(1).lower()] = float(m.group(2))
        m = re.match(r"^(\w+): \S+=\S+ AT ([-\d.eE+]+)", ln)
        if m: d[m.group(1).lower()] = float(m.group(2))
        m = re.match(r"^(\w+)=([-\d.eE+]+)", ln)
        if m: d[m.group(1).lower()] = float(m.group(2))
    for k in list(d):
        if k.startswith("t") and isinstance(d[k], float) and k not in ("tlo_nr", "tlo_pg", "tlo_ok", "tnr_margin") and d[k] < 1e-6: d[k] = None
    return d
out = {}
for p in sorted(H.glob("S9*_SIM010.log")):
    m = meas(p)
    if m: out[p.stem] = m
json.dump(out, open(H / "S9_SIM010_summary.json", "w"), indent=0)
print(len(out), {v["_ver"] for v in out.values()})
