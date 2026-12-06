#!/usr/bin/env python3
"""Print per-step .meas table for selected measures: steptab.py <log> m1 m2 ..."""
import sys
from meas import parse
s, M = parse(sys.argv[1]); ks = [k.lower() for k in sys.argv[2:]]
for i, x in enumerate(s or ["-"]):
    print(x, " ".join(f"{k}={M[k][i]:.5g}" if k in M and i < len(M[k]) and M[k][i] is not None else f"{k}=NA" for k in ks))
