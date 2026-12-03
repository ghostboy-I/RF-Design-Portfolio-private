#!/usr/bin/env python3
"""Extract .meas results from an ngspice/LTspice log and optionally compare to limits.
Usage: parse_results.py <log> [--limits limits.json]
limits.json: {"meas_name": {"min": x, "max": y, "req": "REQ-002"}}
Exit 1 if any limit fails or a limited measurement is missing."""
import argparse, json, re, sys
ap = argparse.ArgumentParser(); ap.add_argument("log"); ap.add_argument("--limits"); a = ap.parse_args()
text = open(a.log, errors="replace").read()
meas = {}
for m in re.finditer(r"^\s*([A-Za-z_]\w*)\s*=\s*([-+]?\d[\d.eE+-]*)", text, re.M):
    try: meas[m.group(1).lower()] = float(m.group(2))
    except ValueError: pass
for m in re.finditer(r"^\s*([A-Za-z_]\w*):\s*.*?=\s*([-+]?\d[\d.eE+-]*)", text, re.M):  # LTspice: name: V(x)=val at t
    try: meas[m.group(1).lower()] = float(m.group(2))
    except ValueError: pass
for k in ("tnom", "temp"): meas.pop(k, None)
errors = [l for l in text.splitlines() if re.search(r"^\s*error|\bfailed\b|singular matrix|timestep too small", l, re.I)]
res = {"measurements": meas, "log_errors": errors[:20], "checks": []}
ok = not errors
if a.limits:
    for name, lim in json.load(open(a.limits)).items():
        v = meas.get(name.lower())
        p = v is not None and lim.get("min", -1e300) <= v <= lim.get("max", 1e300)
        ok &= p
        res["checks"].append({"meas": name, "value": v, **lim, "result": "PASS" if p else "FAIL"})
res["overall"] = "PASS" if ok else "FAIL"
print(json.dumps(res, indent=2)); sys.exit(0 if ok else 1)
