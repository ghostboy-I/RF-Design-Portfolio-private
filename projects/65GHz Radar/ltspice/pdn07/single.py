#!/usr/bin/env python3
"""single.py <name> <var> <v1> [v2 ...] [--ms 100n]: write unstepped copies RR_<name>_<var><v>.cir with .param VAR=v (optionally another max step). Prints names."""
import sys, re
a = sys.argv[1:]; ms = None
if "--ms" in a: i = a.index("--ms"); ms = a[i+1]; a = a[:i] + a[i+2:]
nm, var, vals = a[0], a[1], a[2:]; s = open(nm + ".cir").read(); out = []
for v in vals:
    t = re.sub(rf"^\.step param {var} .*$", f".param {var}={v}", s, count=1, flags=re.M | re.I)
    if ms: t = re.sub(r"^(\.tran 0 \S+ 0 )\S+( uic)$", rf"\g<1>{ms}\2", t, count=1, flags=re.M)
    f = "RR_" + nm.replace("_SIM005", f"_{var.lower()}{v}" + (f"_ms{ms}" if ms else "") + "_SIM005"); open(f + ".cir", "w").write(t); out.append(f)
print(" ".join(out))
