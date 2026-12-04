#!/usr/bin/env python3
"""Parse LTspice logs (stepped or not) into {meas: [(step_label, value)]}. AC values '(xdB,y°)' -> dB number;
'mag(...)=(a,b)' forms are parsed as the first number. Usage: steplog.py <log> [meas_regex]"""
import re, sys, json
def parse(path):
    txt = open(path, errors="replace").read()
    steps = re.findall(r"^\.step (.+)$", txt, re.M)
    out = {}
    # stepped tables
    for m in re.finditer(r"^Measurement: (\w+)\n\s+step\t[^\n]*\n((?:\s+\d+\t[^\n]*\n)+)", txt, re.M):
        vals = []
        for l in m.group(2).strip().splitlines():
            p = l.split("\t"); k = int(p[0]); v = p[1].strip()
            mm = re.match(r"\(?\s*([-+\d.eE]+)", v); vals.append((steps[k - 1] if k - 1 < len(steps) else str(k), float(mm.group(1)) if mm else None))
        out[m.group(1).lower()] = vals
    # failed stepped measurements
    for m in re.finditer(r"^Measurement: (\w+)\n\s+step\t[^\n]*\n", txt, re.M):
        out.setdefault(m.group(1).lower(), [])
    # unstepped
    for m in re.finditer(r"^(\w+): .*?=\s*\(?([-+\d.eE]+)", txt, re.M):
        out.setdefault(m.group(1).lower(), [("", float(m.group(2)))])
    for m in re.finditer(r'^Measurement "(\w+)" FAIL', txt, re.M):
        out.setdefault(m.group(1).lower(), [("", None)])
    return txt.splitlines()[0], steps, out
if __name__ == "__main__":
    ver, steps, d = parse(sys.argv[1]); rx = re.compile(sys.argv[2] if len(sys.argv) > 2 else ".", re.I)
    print(ver)
    for k, v in d.items():
        if rx.search(k): print(k, v)
