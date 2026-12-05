#!/usr/bin/env python3
"""split.py <name> <var> <a> <b> <inc> <n>: rewrite '.step param VAR a b inc' of <name>.cir into files of n steps (<name>_sNN)."""
import sys, re
nm, var, a, b, inc, n = sys.argv[1], sys.argv[2], *map(float, sys.argv[3:6]), int(sys.argv[6])
s = open(nm + ".cir").read(); out = []; x = a; k = 0
while x <= b:
    hi = min(x + inc*(n-1), b)
    t = re.sub(rf"^\.step param {var} .*$", f".step param {var} {x:g} {hi:g} {inc:g}", s, count=1, flags=re.M)
    f = nm.replace("_SIM004", f"_s{k:02d}_SIM004"); open(f + ".cir", "w").write(t); out.append(f); x = hi + inc; k += 1
print(" ".join(out))
