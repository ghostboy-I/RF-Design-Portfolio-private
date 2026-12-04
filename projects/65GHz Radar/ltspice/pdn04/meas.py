#!/usr/bin/env python3
"""SIM_002: parse stepped LTspice .meas tables -> {meas: [values per step]} and step labels."""
import re, sys, json
def parse(log):
    t = open(log, errors="replace").read()
    steps = re.findall(r"^\.step (.+)$", t, re.M)
    M = {}
    for blk in re.split(r"\nMeasurement: ", t)[1:]:
        lines = blk.splitlines(); name = lines[0].strip(); vals = []
        for l in lines[2:]:
            p = l.split("\t")
            if len(p) < 2 or not p[0].strip().isdigit(): 
                if l.strip() == "": break
                continue
            try: vals.append(float(p[1]))
            except ValueError: vals.append(None)
        M[name] = vals
    if not steps:  # unstepped: "name: ... = val" lines
        for m in re.finditer(r"^(\w+): .*?=([-+\d.eE]+)", t, re.M):
            M.setdefault(m.group(1).lower(), [float(m.group(2))])
    return steps, M
if __name__ == "__main__":
    s, M = parse(sys.argv[1])
    for k in sys.argv[2:] or M:
        v = [x for x in M.get(k, []) if x is not None]
        if v: print(f"{k:16s} n={len(v):3d} min {min(v):.6g} max {max(v):.6g}")
