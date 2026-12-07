#!/usr/bin/env python3
"""SIM_008: variant Vb re-run of S7-1f (burst-onset PGOOD dip) and S7-3c (max-C start-up) with the CD_016 PGOOD falling deglitch.
Template pdn_template10.cir from circuit_design/pdn.cir rev 0.5-draft CD_016 (sha256 47248b9a...), parameterisation only (mktemplate10.py).
Single-point netlists only (asserted). Usage: gen10.py base | gen10.py ks <KS> <TDG> <J...> | gen10.py su <KS> <TDG>
Test-bench ICs for S7-1: V(DB)=20m, V(NRESET)=3.3 (PGOOD debounce already complete, NRESET released before the burst) - not a circuit change."""
import sys, gen08 as g
from pathlib import Path
H = Path(__file__).parent; v = "Vb"
src = (H / "gen08.py").read_text(); a = src.index("    s1m = []"); b = src.index("    S1O = ")
ns = dict(NUM=g.NUM); exec("if True:\n" + src[a:b], ns)
S1BODY = ns["S1BODY"].replace(".step param KS list 1 10\n", ""); s1m = ns["s1m"]
def ksn(ks): return ("%g" % ks).replace(".", "p")
ADD = """* SIM_008 PGOOD / NRESET measurements (UV typ -40 mV in model; worst -29 mV reported as dwell only)
.ic V(DB)=20m V(NRESET)=3.3
.meas tran TLO_FB2_0960 INTEG u(0.96-V(FB_B2_S)) FROM=0.45m TO=1.0m
.meas tran TLO_FB2_0971 INTEG u(0.971-V(FB_B2_S)) FROM=0.45m TO=1.0m
.meas tran TLO_OK INTEG u(0.5-V(OK)) FROM=0.45m TO=1.0m
.meas tran TLO_OK_ALL INTEG u(0.5-V(OK)) FROM=0 TO=1.0m
.meas tran DIP1_OK TRIG V(OK) VAL=0.5 TD=0.45m FALL=1 TARG V(OK) VAL=0.5 TD=0.45m RISE=1
.meas tran NG_MAX MAX V(NG) FROM=0 TO=1.0m
.meas tran DB_MIN MIN V(DB) FROM=0 TO=1.0m
.meas tran NR_MIN MIN V(NRESET) FROM=0 TO=1.0m
.meas tran T_NR_FALL WHEN V(NRESET)=1.57 FALL=1
.meas tran T_NR_RISE WHEN V(NRESET)=1.57 RISE=1
.meas tran TLO_NR INTEG u(1.57-V(NRESET)) FROM=0 TO=1.0m
"""
def s71(ks, tdg, J):
    o = dict(TE="100n", VIN_NOM=4.75, VSTART=4.75, KS=ks, TDG=f"{tdg}u"); o.update(g.SUB); o["VSM"] = 1
    n = g.loadstep(f"SP81_{v}_KS{ksn(ks)}_TDG{tdg}_J{J:03d}{g.SUF}", v, o, f"* J list (single point)\n.param J={J}\n{g.bits('J', 7)}",
                   f"S8-1 single point J {J}, KS {ks}, TDG {tdg}u, VIN 4.75, TE 100n")
    p = H / f"{n}.cir"; s = p.read_text(); assert s.endswith(".end\n"); p.write_text(s[:-5] + ADD + ".end\n"); return n
SUM = """.meas tran T_NR_R1 WHEN V(NRESET)=1.57 RISE=1
.meas tran T_NR_F1 WHEN V(NRESET)=1.57 FALL=1
.meas tran T_NR_R2 WHEN V(NRESET)=1.57 RISE=2
.meas tran NG_MAX_POST MAX V(NG) FROM=19m TO=42m
.meas tran DB_MIN_POST MIN V(DB) FROM=19m TO=42m
.meas tran NR_MIN_POST MIN V(NRESET) FROM=19m TO=42m
.meas tran TLO_OK_POST INTEG u(0.5-V(OK)) FROM=19m TO=42m
.meas tran TLO_FB2_0960_POST INTEG u(0.96-V(FB_B2_S)) FROM=19m TO=42m
.meas tran TLO_FB2_0971_POST INTEG u(0.971-V(FB_B2_S)) FROM=19m TO=42m
.meas tran FB2_MIN_POST MIN V(FB_B2_S) FROM=19m TO=42m
.meas tran TLO_NR_POST INTEG u(1.57-V(NRESET)) FROM=19m TO=42m
"""
def s73(ks, tdg):
    S1O = dict(SS=1, D0="5m", D1="5m", D2="2m", D3=0, TL="20m", VSTART=0)
    body = S1BODY.replace(".tran 0 30m 0 2u", ".tran 0 42m 0 2u").replace("V(OK) V(VIN_5V)", "V(OK) V(NG) V(DB) V(VIN_5V)")
    assert ".tran 0 42m" in body and "V(NG)" in body
    n = g.write(f"SP83_maxC_{v}_KS{ksn(ks)}_TDG{tdg}{g.SUF}", v, dict(S1O, KS=ks, TDG=f"{tdg}u", TVR="200u", VIN_NOM=5.25, SLEWX="4.4k", CS=1, P33="10m", PD="10m", P52="25m"),
                body + "\n".join(s1m) + "\n" + SUM, f"S8-3 start-up max C, VIN 0->5.25 in 200u, SLEW 4.4k, KS {ks}, TDG {tdg}u, tran 42 ms", ic=False)
    return n
if __name__ == "__main__":
    Q = []
    if sys.argv[1] == "base":
        for tdg in (4, 7, 10):
            Q += [s71(1, tdg, J) for J in range(0, 128, 2)] + [s71(10, tdg, J) for J in (0, 4, 6, 22, 68, 70, 90, 126)] + [s73(1, tdg), s73(10, tdg)]
    elif sys.argv[1] == "ks": Q += [s71(float(sys.argv[2]), int(sys.argv[3]), int(J)) for J in sys.argv[4:]]
    elif sys.argv[1] == "su": Q.append(s73(float(sys.argv[2]), int(sys.argv[3])))
    for n in Q: assert ".step" not in (H / f"{n}.cir").read_text(), n
    print(" ".join(Q))
