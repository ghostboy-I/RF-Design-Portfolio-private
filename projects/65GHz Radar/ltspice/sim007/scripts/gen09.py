#!/usr/bin/env python3
"""SIM_007 G4 record set, variant Vb (2 oz L3, local sense), single-point netlists only (no .step). Built on SIM_006 gen08 (pdn_template08 from
circuit_design/pdn.cir rev 0.5-draft CD_014 sha256 6e847ea8...). Vb: RS1=0 RS2=0 RPCB10V=0.289m RPCB12V=0.85m RSNS=50m."""
import gen08 as g
from pathlib import Path
H = Path(__file__).parent; Q = []; v = "Vb"
src = (H / "gen08.py").read_text(); a = src.index("    s1m = []"); b = src.index("    S1O = ")
ns = dict(NUM=g.NUM); exec("if True:\n" + src[a:b], ns)
S1BODY = ns["S1BODY"].replace(".step param KS list 1 10\n", ""); s1m = ns["s1m"]
assert ".step" not in S1BODY
# S7-1: SIM_005 S7-KS1 64-corner set (J even 0..126), stimulus (i), VIN 4.75, TE 100n, VSM 1 ; KS 1 (all 64) and KS 10 (SIM_006 8 corners)
def sp(ks, J):
    o = dict(TE="100n", VIN_NOM=4.75, VSTART=4.75, KS=ks); o.update(g.SUB); o["VSM"] = 1
    return g.loadstep(f"SP71_{v}_KS{ks}_J{J:03d}{g.SUF}", v, o, f"* J list (single point, 200n max step as SIM_006)\n.param J={J}\n{g.bits('J', 7)}", f"S7-1 single point J {J}, KS {ks}, VIN 4.75, TE 100n")
ADD = """* SIM_007 PGOOD-window dwell (datasheet UV -40 mV typ, -29 mV worst; invalid-output deglitch 4-10 us, typ 7 us)
.meas tran TLO_FB2_0960 INTEG u(0.96-V(FB_B2_S)) FROM=0.45m TO=1.0m
.meas tran TLO_FB2_0971 INTEG u(0.971-V(FB_B2_S)) FROM=0.45m TO=1.0m
.meas tran TLO_FB1_1160 INTEG u(1.16-V(FB_B1_S)) FROM=0.45m TO=1.0m
.meas tran TLO_FB1_1171 INTEG u(1.171-V(FB_B1_S)) FROM=0.45m TO=1.0m
.meas tran TLO_OK INTEG u(0.5-V(OK)) FROM=0.45m TO=1.0m
.meas tran DIP1_FB2_0960 TRIG V(FB_B2_S) VAL=0.96 TD=0.45m FALL=1 TARG V(FB_B2_S) VAL=0.96 TD=0.45m RISE=1
.meas tran DIP1_FB2_0971 TRIG V(FB_B2_S) VAL=0.971 TD=0.45m FALL=1 TARG V(FB_B2_S) VAL=0.971 TD=0.45m RISE=1
.meas tran DIP2_FB2_0971 TRIG V(FB_B2_S) VAL=0.971 TD=0.45m FALL=2 TARG V(FB_B2_S) VAL=0.971 TD=0.45m RISE=2
"""
def sp(ks, J, _sp=sp):
    n = _sp(ks, J); p = H / f"{n}.cir"; s = p.read_text(); assert s.endswith(".end\n"); p.write_text(s[:-5] + ADD + ".end\n"); return n
Q += [sp(1, J) for J in range(0, 128, 2)] + [sp(10, J) for J in (0, 4, 6, 22, 68, 70, 90, 126)]
# S7-3 start-up: max C (VIN 0->5.25 in 200u, SLEW 4.4k, ceramic x1.0, polymer ESR 10m) and nominal C (VIN 0->4.75 in 10m, SLEW 3.8k), KS 1 / 10
S1O = dict(SS=1, D0="5m", D1="5m", D2="2m", D3=0, TL="20m", VSTART=0)
for ks in (1, 10):
    Q.append(g.write(f"SP73_maxC_{v}_KS{ks}{g.SUF}", v, dict(S1O, KS=ks, TVR="200u", VIN_NOM=5.25, SLEWX="4.4k", CS=1, P33="10m", PD="10m", P52="25m"),
                     S1BODY + "\n".join(s1m), f"S7-3 start-up max C, VIN 0->5.25 in 200u, SLEW 4.4k, KS {ks}", ic=False))
    Q.append(g.write(f"SP73_nom_{v}_KS{ks}{g.SUF}", v, dict(S1O, KS=ks, TVR="10m", VIN_NOM=4.75), S1BODY + "\n".join(s1m),
                     f"S7-3 start-up nominal C, VIN 0->4.75 in 10m, SLEW 3.8k, KS {ks}", ic=False))
# S7-4 ripple (SIM_006 S6-4 netlist body)
m = []
for n in ["VB2_1V0", "VDD_1V0_RF", "VB3_1V8", "VDD_1V8_RF", "VDD_1V8_VCO", "VDD_1V8_CLK", "VDD_1V2", "VB1_1V2", "VDD_3V3"]:
    m += [f".meas tran PP_{n} PP V({n}) FROM=0.35m TO=0.6m", f".meas tran AVG_{n} AVG V({n}) FROM=0.35m TO=0.6m"]
an = (".tran 0 0.6m 0 1n uic\n.options method=gear plotwinsize=0 numdgt=15 reltol=1e-4\n"
      ".save V(VB2_1V0) V(VDD_1V0_RF) V(VB3_1V8) V(VDD_1V8_RF) V(VDD_1V8_VCO) V(VDD_1V8_CLK) V(VDD_1V2) V(VB1_1V2) V(VDD_3V3) V(VIN_5V)\n"
      + "\n".join(m) + "\n.four 4meg 5 200 V(VDD_1V0_RF) V(VDD_1V8_RF) V(VDD_1V2) V(VB2_1V0)")
Q.append(g.write(f"S74_rip_{v}{g.SUF}", v, dict(SW=1, CH=0, TL="0.05m"), an, "S7-4 switching ripple fsw 4 MHz VIN 5.0"))
# S7-2 loop gain, single points: nominal + SIM_006 worst-PM cases per buck (KS 10 worst set used at both KS)
LG = {"nomLD1": dict(LD=1, P33="15m", L5M=1, LCUX="1f", CS=1, R100X="10m"), "nomLD0": dict(LD=0, P33="15m", L5M=1, LCUX="1f", CS=1, R100X="10m"),
      "wB1": dict(LD=0, P33="25m", L5M=0.8, LCUX="0.3n", CS=1, R100X="20.15m"), "wB1LD1": dict(LD=1, P33="25m", L5M=0.8, LCUX="0.3n", CS=1, R100X="20.15m"),
      "wB2": dict(LD=0, P33="25m", L5M=1.2, LCUX="0.3n", CS=1, R100X="10m"), "wB3": dict(LD=0, P33="25m", L5M=0.8, LCUX="1f", CS=1, R100X="10m"),
      "wB2ks1": dict(LD=0, P33="10m", L5M=1.2, LCUX="0.3n", CS=1, R100X="10m"), "wB1ks1": dict(LD=0, P33="10m", L5M=0.8, LCUX="0.3n", CS=1, R100X="10m")}
for ks in (10, 1):
    for c, p in LG.items():
        if c.endswith("ks1") and ks == 10: continue
        o = dict(CH=0, TL="1", KS=ks, INJ1=1, INJ2=1, INJ3=1, PD="{P33}"); o.update(p)
        Q.append(g.linearise(g.write(f"SP72_lg_{v}_KS{ks}_{c}{g.SUF}", v, o, f"{g.LGDC}\n.ac dec 100 100 30meg\n.save V(FB1) V(FB_B1_S) V(FB2) V(FB_B2_S) V(FB3) V(VB3_1V8)",
                                     f"S7-2 loop gain single point KS {ks} case {c} {p}", ic=False)))
# S7-5 Zout single points: K8 nominal, K9 nominal + 0.3 nH copper, K4/K5 (SIM_006 KS10 1V0 min corners), K2 (SIM_006 1V0 max 13.12 mohm), K1 (SIM_006 1V2 max 30.4 mohm)
ZK = {"K8": dict(P33="15m", L5M=1, CS=1, LCUX="1f"), "K9": dict(P33="15m", L5M=1, CS=1, LCUX="0.3n"),
      "K4": dict(P33="10m", L5M=0.8, CS=1.0, LCUX="1f"), "K5": dict(P33="25m", L5M=0.8, CS=1.0, LCUX="1f"),
      "K2": dict(P33="10m", L5M=1.2, CS=0.8, LCUX="1f"), "K1": dict(P33="25m", L5M=0.8, CS=0.8, LCUX="1f")}  # SIM_006 K index: k0 ESR 25m, k1 L5 1.2, k2 C x1.0
ZAN = g.LGDC.replace("{if(LD,2.0,0.6)}", "0.6").replace("{if(LD,0.67,0.22)}", "0.22").replace("{if(LD,1.0,0.3)}", "0.3") + """
IZB 0 VDD_1V0_RF AC 1
IZD 0 VDD_1V8_RF AC 1
IZC 0 VDD_1V2 AC 1
.ac dec 100 1k 10meg
.save V(VDD_1V0_RF) V(VDD_1V8_RF) V(VDD_1V2)"""
for ks in (10, 1):
    for k, p in ZK.items():
        o = dict(CH=0, TL="1", KS=ks, PD="{P33}"); o.update(p)
        Q.append(g.linearise(g.write(f"SP75_zout_{v}_KS{ks}_{k}{g.SUF}", v, o, ZAN, f"S7-5 Zout single point KS {ks} {k} {p}", ic=False)))
for n in Q: assert ".step" not in (H / f"{n}.cir").read_text(), n
open(H / "queue_all.txt", "w").write(" ".join(Q)); print(len(Q))
