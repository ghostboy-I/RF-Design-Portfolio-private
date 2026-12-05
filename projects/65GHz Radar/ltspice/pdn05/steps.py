#!/usr/bin/env python3
"""print per-step values of selected measurements"""
import sys
from meas import parse
st, M = parse(sys.argv[1]); ks = sys.argv[2:] or list(M)
for i, s in enumerate(st or ["-"]):
    print(s, " ".join(f"{k}={M[k][i]:.5g}" for k in ks if k in M and i < len(M[k]) and M[k][i] is not None))
