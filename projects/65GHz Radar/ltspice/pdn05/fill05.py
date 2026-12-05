#!/usr/bin/env python3
"""SIM_003: regenerate factorial / MC corners that are missing (runs lost to the 900 s timeout or to a full disk) as 8/16-step fill netlists."""
import re, glob
from gen05 import loadstep, FAC, SUB, BITS, JB, FSAVE, SUF
from meas import parse
def have(pre, var):
    got = set()
    for log in glob.glob(pre + "*_SIM003.log"):
        t_ = open(log, errors="replace").read()
        if "Total elapsed" not in t_ or "Measurement:" not in t_: continue
        st, M = parse(log)
        got |= {int(float(re.search(rf"{var}=([\d.e+]+)", s).group(1))) for s in st}
    return got
Q = []
of = dict(TE="100n", VIN_NOM=4.75, VSTART=4.75, KS=10); of.update(FAC)
mc = dict(TE="1u", VSM="{mc(1,0.02)}", CS="{mc(0.9,0.111)}", L5M="{mc(1,0.2)}", L6M="{mc(1,0.2)}", FBM="{mc(1,0.3)}", DCRM="{mc(1.15,0.13)}",
          ESRM="{mc(1.5,0.333)}", P33="{mc(17.5m,0.4286)}", P52="{mc(32.5m,0.2308)}", R5DCR="{mc(0.70m,0.1143)}", PD="{mc(17.5m,0.4286)}", R93X="{mc(15m,0.01)}", R94X="{mc(15m,0.01)}")
oj = dict(TE="100n", VIN_NOM=4.75, VSTART=4.75, KS=1); oj.update(SUB)
for pre, var, N, st, o, n, b, s10 in (("S10_fac_i_", "idx", 256, "i", of, 16, BITS, True), ("S7KS1_sub_ii_", "j", 64, "ii", oj, 8, JB, False), ("S7_fac_i_", "idx", 512, "i", of, 16, BITS, False), ("S7_fac_ii_", "idx", 512, "ii", of, 8, BITS, False), ("S7_mc_i_", "run", 101, "i", mc, 16, "", False), ("S7_mc_ii_", "run", 101, "ii", mc, 8, "", False)):
    miss = sorted(set(range(1 if var == "run" else 0, N)) - have(pre, var))
    for k in range(0, len(miss), n):
        L = miss[k:k+n]; nm = f"{pre}f{L[0]:03d}{SUF}"
        Q.append(loadstep(nm, o, f".step param {var.upper()} list {' '.join(map(str, L))}\n{b}", f"fill {pre} {var} {L[0]}-{L[-1]}", stim=st, chirps_ms=0.5, save=FSAVE, s10=s10))
    print(pre, len(miss), "missing")
open("queue_fill.txt", "w").write(" ".join(Q)); print(len(Q), "fill netlists")
