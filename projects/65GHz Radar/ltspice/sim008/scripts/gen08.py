#!/usr/bin/env python3
"""SIM_007 netlist generator (pdn_template10.cir, CD_014). Methods from SIM_005 gen07.py (same corner sets, stimuli, linear loop model).
Variants V0 Vl Va1 Va2 Va3 Vb (handoff CD_014 table). Writes <name>_SIM007.cir and queue_<k>.txt."""
import re
from pathlib import Path
H = Path(__file__).parent
T = (H / "pdn_template10.cir").read_text()
SUF = "_SIM008"
VAR = {"V0": dict(RS1=0, RS2=0, RPCB10V="0.5m", RPCB12V="1u"), "Vl": dict(RS1=0, RS2=0, RPCB10V="0.578m", RPCB12V="1.7m"),
       "Va1": dict(RS1=0, RS2=1, RPCB10V="0.578m", RPCB12V="1.7m"), "Va2": dict(RS1=1, RS2=1, RPCB10V="0.578m", RPCB12V="1.7m"),
       "Va3": dict(RS1=1, RS2=0, RPCB10V="0.578m", RPCB12V="1.7m"), "Vb": dict(RS1=0, RS2=0, RPCB10V="0.289m", RPCB12V="0.85m")}
DEF = dict(SW=0, SS=0, FSW="4meg", VIN_NOM=5.0, VSTART=5.0, TVR="1u", D0=0, D1=0, D2=0, D3=0, TL="0.3m", TPRE="0.2m", CH=1, TE="1u",
           TCX="89.1u", TRX="59.1u", KS=10, RIB=0.05, ESLB="0.9n", VO2=1.000, VO3=1.800, CS=1, ESRM=1, P33="15m", P52="30m",
           PD="15m", R93X="15m", R94X="10m", R100X="10m", RDX="33m", SLEWX="3.8k", L5M=1, L6M=1, FBM=1, DCRM=1, R5DCR="0.78m",
           VSM=1, R9X=0.68, INJ1=0, INJ2=0, INJ3=0, LCUX="1f", RSNS="50m", TDG="7u")
IC = (".ic V(VDD_3V3)=3.3 V(VDD_1V2)=1.2 V(VB1_1V2)=1.2 V(FB_B1_S)=1.2 V(FB_B2_S)=1.0 V(VB2_1V0)=1.0 V(VDD_1V0_RF)=1.0 V(VB3_1V8)=1.8 V(VDD_1V8_RF)=1.8 "
      "V(VDD_1V8_VCO)=1.8 V(VDD_1V8_CLK)=1.8 V(VIN_5V)=4.6 V(VIN_OR)=4.65 V(VIN_BARREL)=5")
NUM = ".options cshunt=1e-12 method=gear reltol=1e-4"
def write(name, var, over, analysis, note, ic=True):
    p = dict(DEF); p.update(VAR[var]); p.update(over)
    pl = [f"* ---- SIM_008 rev 0.5-draft CD_016 variant {var}: {note}"] + [f".param {k}={v}" for k, v in p.items()] + [".param KPB={2*KS} KIB={2e4*KS}"]
    s = T.replace("@@PARAMS@@", "\n".join(pl)).replace("@@ANALYSIS@@", ((IC + "\n") if ic else "") + analysis)
    s = s.replace("* pdn_template10", f"* {name}: variant {var}; {note}\n* pdn_template10", 1)
    (H / f"{name}.cir").write_text(s); return name
RAILS = [("V10", "VDD_1V0_RF"), ("VB2", "VB2_1V0"), ("FB2", "FB_B2_S"), ("V18", "VDD_1V8_RF"), ("VCO", "VDD_1V8_VCO"), ("CLK", "VDD_1V8_CLK"),
         ("V12", "VDD_1V2"), ("VB1", "VB1_1V2"), ("FB1", "FB_B1_S"), ("V33", "VDD_3V3")]
def lsmeas(t0, tend):
    m = []
    for k, n in RAILS: m += [f".meas tran {k}_MIN MIN V({n}) FROM={t0} TO={tend}", f".meas tran {k}_MAX MAX V({n}) FROM={t0} TO={tend}"]
    m += [f".meas tran VIN5_MIN MIN V(VIN_5V) FROM=0.45m TO={tend}", f".meas tran V12_MIN_ALL MIN V(VDD_1V2) FROM=0.45m TO={tend}",
          f".meas tran V12_MAX_ALL MAX V(VDD_1V2) FROM=0.45m TO={tend}", f".meas tran OK_MIN MIN V(OK) FROM=0.45m TO={tend}",
          f".meas tran V10_DC AVG V(VDD_1V0_RF) FROM=0.42m TO=0.49m", f".meas tran VB2_DC AVG V(VB2_1V0) FROM=0.42m TO=0.49m",
          f".meas tran V12_DC AVG V(VDD_1V2) FROM=0.42m TO=0.49m", f".meas tran VB1_DC AVG V(VB1_1V2) FROM=0.42m TO=0.49m"]
    return "\n".join(m)
FSAVE = ".save V(VDD_1V0_RF) V(VB2_1V0) V(FB_B2_S) V(VDD_1V8_RF) V(VDD_1V8_VCO) V(VDD_1V8_CLK) V(VDD_1V2) V(VB1_1V2) V(FB_B1_S) V(VDD_3V3) V(VIN_5V) V(OK) V(NG) V(DB) V(NRESET)"
def loadstep(name, var, over, steps, note, chirps_ms=0.5):
    o = dict(TPRE="0.2m"); o.update(over); tend = f"{0.5 + chirps_ms:.4f}m"
    ms = "200n" if any(x in steps for x in ("IDX", "J ", "J list")) else "20n"
    return write(name, var, o, f".tran 0 {tend} 0 {ms} uic\n{NUM}\n{steps}\n{FSAVE}\n{lsmeas('0.45m', tend)}", f"{note}; stimulus (i)")
LIN = """.subckt BUCKLIN vin lx fb gnd params: VO=1 RON=25m KP=20 KI=2e5 RI=0.05
Vref ref gnd {VO}
Gint gnd int ref fb {KI}
Cint int gnd 1
Rint int gnd 1G
Esw swn gnd value={V(ref)+V(int)+KP*(V(ref)-V(fb))-RI*I(Vsen)}
Rsw swn swr {RON}
Lb swr lxa 0.47u
RLb lxa lxi 21m
Vsen lxi lx 0
.ends BUCKLIN"""
def linearise(name):
    s = (H / f"{name}.cir").read_text().replace(".subckt CAPR", "* SIM_007 linear small-signal BUCK (as SIM_002-005)\n" + LIN + "\n.subckt CAPR", 1)
    s, n = re.subn(r"^(XB[0-3] VIN_5V \S+ \S+ 0) BUCK params: VO=(\S+) .*$", r"\1 BUCKLIN params: VO=\2 KP={KPB} KI={KIB} RI={RIB}", s, flags=re.M)
    assert n == 4; (H / f"{name}.cir").write_text(s); return name
def bits(var, n): return "\n".join([".param %s%d={floor(%s/%d)-2*floor(%s/%d)}" % (var[0].lower(), k, var, 2**k, var, 2**(k+1)) for k in range(n)])
SUB = dict(VSM="{0.98+0.04*j0}", CS="{0.8+0.2*j1}", L5M="{0.8+0.4*j2}", L6M="{L5M}", P33="{10m+15m*j3}", P52="{25m+15m*j3}", PD="{10m+15m*j4}",
           RDX="{33m*(0.99+0.02*j5)+5m*j5}", R100X="{10m*(0.99+0.02*j5)+5m*j5}", ESRM="{1+j6}", DCRM="{1+0.3*j6}")
def chunks(lo, hi, n, inc=1): return [(a, min(a+(n-1)*inc, hi)) for a in range(lo, hi+1, n*inc)]
LGDC = """IDC10 VDD_1V0_RF 0 {if(LD,2.0,0.6)}
IDC18 VDD_1V8_RF 0 {if(LD,0.67,0.22)}
IDC18v VDD_1V8_VCO 0 0.05
IDC18k VDD_1V8_CLK 0 0.03
IDC12 VDD_1V2 0 {if(LD,1.0,0.3)}
IDC33 VDD_3V3 0 0.075"""
if __name__ == "__main__":
    Q = {}
    # S6-1: SIM_005 S7-KS1 VSM 1.00 64-corner set (J even), stimulus (i), VIN 4.75, TE 100n; KS 1 and KS 10
    for ks in (1, 10):
        Q[f"s61_ks{ks}"] = []
        for v in VAR:
            o = dict(TE="100n", VIN_NOM=4.75, VSTART=4.75, KS=ks); o.update(SUB); o["VSM"] = 1
            Q[f"s61_ks{ks}"] += [loadstep(f"S61_{v}_KS{ks}_c{a:03d}{SUF}", v, o, f".step param J {a} {b} 2\n{bits('J', 7)}", f"S6-1 SIM_005 S7-KS1 64-corner set J {a}-{b} even (VSM 1), KS {ks}, VIN 4.75, TE 100n")
                                 for a, b in chunks(0, 126, 16, 2)]
    # S6-6: RSNS 1 ohm, Va1/Va2: J 0 (nominal-ish), 4, 68 (SIM_005 worst) x KS 1/10 ; plus 0.05 ohm reference in the same file
    Q["s66"] = []
    for v in ("Va1", "Va2"):
        o = dict(TE="100n", VIN_NOM=4.75, VSTART=4.75); o.update(SUB); o["VSM"] = 1
        Q["s66"].append(loadstep(f"S66_{v}{SUF}", v, o, f".step param RSNS list 50m 1\n.step param KS list 1 10\n.step param J list 0 4 68\n{bits('J', 7)}", "S6-6 RSNS 0.05/1 ohm x KS 1/10 x J 0/4/68"))
    # S6-2: loop gain, 64 steps: LD x polymer ESR (P33=PD) 10/25 x L5 0.8/1.2 x copper L 0/0.3n x ceramic C 0.8/1.0 x R100 10/20.15m ; KS 10 and 1
    Q["lg"] = []
    for v in VAR:
        for ks in (10, 1):
            for rs in (("50m",) + (("1",) if v in ("Va1", "Va2") else ())):
                o = dict(CH=0, TL="1", KS=ks, INJ1=1, INJ2=1, INJ3=1, PD="{P33}", RSNS=rs)
                st = ".step param LD list 0 1\n.step param P33 list 10m 25m\n.step param L5M list 0.8 1.2\n.step param LCUX list 1f 0.3n\n.step param CS list 0.8 1.0\n.step param R100X list 10m 20.15m"
                nm = f"S62_lg_{v}_KS{ks}" + ("_rsns1" if rs == "1" else "") + SUF
                Q["lg"].append(linearise(write(nm, v, o, f"{LGDC}\n{st}\n.ac dec 100 100 30meg\n.save V(FB1) V(FB_B1_S) V(FB2) V(FB_B2_S) V(FB3) V(VB3_1V8)",
                                               f"S6-2 loop gain KS {ks} RSNS {rs}: LD x polymer ESR 10/25 (all) x L5 0.8/1.2 x copper L 0/0.3n x ceramic C 0.8/1.0 x R100 10/20.15m", ic=False)))
    # S6-5: Zout, K0-7 = polymer ESR 10/25 x L5 0.8/1.2 x ceramic C 0.8/1.0, K8 nominal, K9 nominal + copper L 0.3 nH; KS 1/10
    Q["zout"] = []
    for v in VAR:
        o = dict(CH=0, TL="1", P33="{if(K<8,if(k0,25m,10m),15m)}", PD="{if(K<8,if(k0,25m,10m),15m)}", L5M="{if(K<8,if(k1,1.2,0.8),1)}",
                 CS="{if(K<8,if(k2,1.0,0.8),1)}", LCUX="{if(K==9,0.3n,1f)}")
        an = LGDC.replace("{if(LD,2.0,0.6)}", "0.6").replace("{if(LD,0.67,0.22)}", "0.22").replace("{if(LD,1.0,0.3)}", "0.3") + f"""
IZB 0 VDD_1V0_RF AC 1
IZD 0 VDD_1V8_RF AC 1
IZC 0 VDD_1V2 AC 1
.step param KS list 1 10
.step param K 0 9 1
{bits('K', 3)}
.ac dec 100 1k 10meg
.save V(VDD_1V0_RF) V(VDD_1V8_RF) V(VDD_1V2)"""
        Q["zout"].append(linearise(write(f"S65_zout_{v}{SUF}", v, o, an, "S6-5 Zout KS 1/10, K0-7 corners, K8 nominal, K9 copper L 0.3 nH", ic=False)))
    # S6-3: start-up (SIM_005 S1 body) + PGOOD chatter
    s1m = []
    for n in ("VDD_3V3", "VDD_1V2", "VDD_1V0_RF", "VDD_1V8_RF", "VB2_1V0", "VB1_1V2"):
        s1m += [f".meas tran VMAX_{n} MAX V({n}) FROM=0 TO=30m", f".meas tran VATNRST_{n} FIND V({n}) WHEN V(NRESET)=1.57 RISE=1"]
    s1m += [".meas tran V10_PRE MAX V(VDD_1V0_RF)*(1-u(V(NRESET)-1.57)) FROM=0 TO=30m", ".meas tran V10_POSTMAX MAX V(VDD_1V0_RF)*u(V(NRESET)-1.57) FROM=0 TO=30m",
            ".meas tran V10_POSTMIN MIN V(VDD_1V0_RF)+5*(1-u(V(NRESET)-1.57)) FROM=0 TO=30m", ".meas tran V12_MAXALL MAX V(VDD_1V2) FROM=0 TO=30m",
            ".meas tran V12_POSTMIN MIN V(VDD_1V2)+5*(1-u(V(NRESET)-1.57)) FROM=0 TO=30m",
            ".meas tran T_OK_R1 WHEN V(OK)=0.5 RISE=1", ".meas tran T_OK_F1 WHEN V(OK)=0.5 FALL=1", ".meas tran T_OK_R2 WHEN V(OK)=0.5 RISE=2",
            ".meas tran T_NRST_F1 WHEN V(NRESET)=1.57 FALL=1", ".meas tran OK_MIN_POST MIN V(OK) FROM=19m TO=30m"]
    S1BODY = f""".tran 0 30m 0 2u
{NUM}
.step param KS list 1 10
.save V(VDD_3V3) V(VDD_1V2) V(VB1_1V2) V(FB_B1_S) V(VB2_1V0) V(FB_B2_S) V(VDD_1V0_RF) V(VB3_1V8) V(VDD_1V8_RF) V(NRESET) V(OK) V(VIN_5V) I(VAM1) I(VAM2) I(VAM3)
RQ10 VDD_1V0_RF 0 100
RQ18 VDD_1V8_RF 0 180
RQ12 VDD_1V2 0 120
RQ33 VDD_3V3 0 330
.meas tran T_3V3_OK WHEN V(VDD_3V3)=3.26 RISE=1
.meas tran T_1V0_OK WHEN V(FB_B2_S)=0.96 RISE=1
.meas tran T_1V8_OK WHEN V(VB3_1V8)=1.76 RISE=1
.meas tran T_1V2_OK WHEN V(FB_B1_S)=1.16 RISE=1
.meas tran T_PGOOD_ALL PARAM max(max(T_3V3_OK,T_1V0_OK),max(T_1V8_OK,T_1V2_OK))
.meas tran T_NRST WHEN V(NRESET)=1.57 RISE=1
.meas tran T_NRST_MARGIN PARAM T_NRST-T_PGOOD_ALL
.meas tran IL1_PK_SU MAX I(VAM1) FROM=0 TO=19m
.meas tran IL2_PK_SU MAX I(VAM2) FROM=0 TO=19m
.meas tran IL3_PK_SU MAX I(VAM3) FROM=0 TO=19m
"""
    S1O = dict(SS=1, D0="5m", D1="5m", D2="2m", D3=0, TL="20m", VSTART=0)
    Q["s63"] = []
    for v in VAR:
        Q["s63"].append(write(f"S63_maxC_{v}{SUF}", v, dict(S1O, TVR="200u", VIN_NOM=5.25, SLEWX="4.4k", CS=1, P33="10m", PD="10m", P52="25m"), S1BODY + "\n".join(s1m),
                              "S6-3 start-up max C (ceramic x1.0, polymer ESR 10m), VIN 0->5.25 in 200u, SLEW 4.4k, KS 1/10", ic=False))
        if v in ("V0", "Va1", "Va2", "Va3"):
            Q["s63"].append(write(f"S63_nom_{v}{SUF}", v, dict(S1O, TVR="10m", VIN_NOM=4.75), S1BODY + "\n".join(s1m),
                                  "S6-3 start-up nominal C, VIN 0->4.75 in 10m, SLEW 3.8k, KS 1/10", ic=False))
    # S6-4: switching ripple 4 MHz VIN 5.0 (SIM_005 S2 method)
    Q["rip"] = []
    for v in VAR:
        m = []
        for n in ["VB2_1V0", "VDD_1V0_RF", "VB3_1V8", "VDD_1V8_RF", "VDD_1V8_VCO", "VDD_1V8_CLK", "VDD_1V2", "VB1_1V2", "VDD_3V3"]:
            m += [f".meas tran PP_{n} PP V({n}) FROM=0.35m TO=0.6m", f".meas tran AVG_{n} AVG V({n}) FROM=0.35m TO=0.6m"]
        a = (".tran 0 0.6m 0 1n uic\n.options method=gear plotwinsize=0 numdgt=15 reltol=1e-4\n"
             ".save V(VB2_1V0) V(VDD_1V0_RF) V(VB3_1V8) V(VDD_1V8_RF) V(VDD_1V8_VCO) V(VDD_1V8_CLK) V(VDD_1V2) V(VB1_1V2) V(VDD_3V3) V(VIN_5V)\n"
             + "\n".join(m) + "\n.four 4meg 5 200 V(VDD_1V0_RF) V(VDD_1V8_RF) V(VDD_1V2) V(VB2_1V0)")
        Q["rip"].append(write(f"S64_rip_{v}{SUF}", v, dict(SW=1, CH=0, TL="0.05m"), a, "S6-4 switching ripple fsw 4 MHz VIN 5.0"))
    for k, v in Q.items(): (H / f"queue_{k}.txt").write_text(" ".join(v)); print(k, len(v))
