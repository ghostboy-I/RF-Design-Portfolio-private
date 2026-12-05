#!/usr/bin/env python3
"""SIM_004 netlist generator, rev 0.4 CD_007 (pdn_template06.cir). Structure from pdn05/gen05.py (SIM_003).
Stimulus (i): static load at TL=0.3 ms, first chirp TPRE 0.2 ms later; (ii): pre-loaded, TPRE 2.2 ms.
All stepped netlists have <= 16 .step points (logistics rule). Writes <name>_SIM004.cir and queue_<k>.txt."""
import re
from pathlib import Path
H = Path(__file__).parent
T = (H / "pdn_template06.cir").read_text()
SUF = "_SIM004"
DEF = dict(SW=0, SS=0, FSW="4meg", VIN_NOM=5.0, VSTART=5.0, TVR="1u", D0=0, D1=0, D2=0, D3=0, TL="0.3m", TPRE="0.2m", CH=1, TE="1u",
           TCX="89.1u", TRX="59.1u", KS=10, RIB=0.05, ESLB="0.9n", VO2=1.000, VO3=1.800, CS=1, ESRM=1, P33="15m", P52="30m",
           PD="15m", R93X="15m", R94X="10m", RDX="33m", RPCB10X="0.7m", SLEWX="3.8k", L5M=1, L6M=1, FBM=1, DCRM=1, R5DCR="0.78m", VSM=1, R9X=0.68, INJ2=0, INJ3=0)
IC = (".ic V(VDD_3V3)=3.3 V(VDD_1V2)=1.2 V(VB2_1V0)=1.0 V(VDD_1V0_RF)=1.0 V(VB3_1V8)=1.8 V(VDD_1V8_RF)=1.8 "
      "V(VDD_1V8_VCO)=1.8 V(VDD_1V8_CLK)=1.8 V(VIN_5V)=4.6 V(VIN_OR)=4.65 V(VIN_BARREL)=5")
NUM = ".options cshunt=1e-12 method=gear reltol=1e-4"
def write(name, over, analysis, note, ic=True):
    p = dict(DEF); p.update(over)
    pl = [f"* ---- SIM_004 rev 0.4 CD_007 scenario: {note}"] + [f".param {k}={v}" for k, v in p.items()] + [".param KPB={2*KS} KIB={2e4*KS}"]
    s = T.replace("@@PARAMS@@", "\n".join(pl)).replace("@@ANALYSIS@@", ((IC + "\n") if ic else "") + analysis)
    s = s.replace("* pdn_template06", f"* {name}: {note}\n* pdn_template06", 1)
    (H / f"{name}.cir").write_text(s); return name
ALLV = ["VIN_BARREL", "VIN_OR", "VIN_5V", "VDD_3V3", "VDD_1V2", "VB2_1V0", "VDD_1V0_RF", "VB3_1V8", "VDD_1V8_RF", "VDD_1V8_VCO", "VDD_1V8_CLK"]
RAILS = [("V10", "VDD_1V0_RF"), ("VB2", "VB2_1V0"), ("V18", "VDD_1V8_RF"), ("VCO", "VDD_1V8_VCO"), ("CLK", "VDD_1V8_CLK"), ("V12", "VDD_1V2"), ("V33", "VDD_3V3")]
def lsmeas(t0, tend):
    m = []
    for k, n in RAILS:
        m += [f".meas tran {k}_MIN MIN V({n}) FROM={t0} TO={tend}", f".meas tran {k}_MAX MAX V({n}) FROM={t0} TO={tend}"]
    m += [f".meas tran V10_MIN_ALL MIN V(VDD_1V0_RF) FROM=0.45m TO={tend}", f".meas tran VIN5_MIN MIN V(VIN_5V) FROM=0.45m TO={tend}",
          f".meas tran IL2_PK MAX I(VAM2) FROM=0.45m TO={tend}", f".meas tran IL3_PK MAX I(VAM3) FROM=0.45m TO={tend}"]
    return "\n".join(m)
STIM = {"i": dict(TPRE="0.2m", t0="0.45m", c0=0.5e-3), "ii": dict(TPRE="2.2m", t0="2.45m", c0=2.5e-3)}
FSAVE = ".save V(VDD_1V0_RF) V(VB2_1V0) V(VDD_1V8_RF) V(VDD_1V8_VCO) V(VDD_1V8_CLK) V(VDD_1V2) V(VDD_3V3) V(VIN_5V) I(VAM2) I(VAM3)"
def loadstep(name, over, steps, note, stim="i", sw=0, chirps_ms=1.0, maxstep=None, method="gear", extra="", save=FSAVE):
    S = STIM[stim]; o = dict(SW=sw, TPRE=S["TPRE"]); o.update(over)
    tend = f"{(S['c0'] + chirps_ms*1e-3)*1e3:.4f}m"
    ms = maxstep or ("1n" if sw else ("200n" if any(x in steps for x in ("IDX", "RUN", "J ")) else "20n"))
    opt = (f".options method={method} reltol=1e-3 plotwinsize=0" if sw else NUM)
    a = f".tran 0 {tend} 0 {ms} uic\n{opt}\n{steps}\n{save}\n{lsmeas(S['t0'], tend)}\n{extra}"
    return write(name, o, a, f"{note}; stimulus ({stim})")
LIN = (H.parent / "pdn05lin.txt").read_text() if (H.parent / "pdn05lin.txt").exists() else None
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
    s = (H / f"{name}.cir").read_text().replace(".subckt CAPR", "* SIM_004 linear small-signal BUCK (as SIM_002/003)\n" + LIN + "\n.subckt CAPR", 1)
    s = re.sub(r"^(XB[0-3] VIN_5V \S+ \S+ 0) BUCK params: VO=(\S+) .*$", r"\1 BUCKLIN params: VO=\2 KP={KPB} KI={KIB} RI={RIB}", s, flags=re.M)
    (H / f"{name}.cir").write_text(s); return name
def bits(var, n): return "\n".join([".param %s%d={floor(%s/%d)-2*floor(%s/%d)}" % (var[0].lower(), k, var, 2**k, var, 2**(k+1)) for k in range(n)])
# S7 512-corner factorial (9 bits; keeps every CD_007 bit; L5/L6/FB3/FB4 share one inductance bit to fit 512):
# b0 VSM .98/1.02 | b1 ceramic C x.8/1 | b2 L5,L6 x.8/1.2 and FB3/FB4 x.7/1.3 | b3 L5/L6 DCR x1/1.3 | b4 ceramic ESR x1/2
# b5 polymer ESR C27/C33/C42/C43 10/25 mohm, C52 25/40 | b6 R93/R94 x0.99 / x1.01+5 mohm layout | b7 C28/C29 ESR 10/25 | b8 R95-R98 33x0.99 / 33x1.01+5 mohm
FAC = dict(VSM="{0.98+0.04*i0}", CS="{0.8+0.2*i1}", L5M="{0.8+0.4*i2}", L6M="{L5M}", FBM="{0.7+0.6*i2}", DCRM="{1+0.3*i3}",
           ESRM="{1+i4}", P33="{10m+15m*i5}", P52="{25m+15m*i5}", R93X="{15m*(0.99+0.02*i6)+5m*i6}", R94X="{10m*(0.99+0.02*i6)+5m*i6}",
           PD="{10m+15m*i7}", RDX="{33m*(0.99+0.02*i8)+5m*i8}")
# S7-KS1 64 subset: VSM j0, ceramic C j1, L5(=L6) j2, polymer ESR j3, C28/C29 ESR j4, R95-R98 j5
SUB = dict(VSM="{0.98+0.04*j0}", CS="{0.8+0.2*j1}", L5M="{0.8+0.4*j2}", L6M="{L5M}", P33="{10m+15m*j3}", P52="{25m+15m*j3}", PD="{10m+15m*j4}", RDX="{33m*(0.99+0.02*j5)+5m*j5}")
def chunks(lo, hi, n): return [(a, min(a+n-1, hi)) for a in range(lo, hi+1, n)]
LGDC = """IDC10 VDD_1V0_RF 0 {if(LD,2.0,0.6)}
IDC18 VDD_1V8_RF 0 {if(LD,0.67,0.22)}
IDC18v VDD_1V8_VCO 0 0.05
IDC18k VDD_1V8_CLK 0 0.03
IDC12 VDD_1V2 0 0.3
IDC33 VDD_3V3 0 0.075"""
if __name__ == "__main__":
    Q = {}
    # ---- P1: S7-KS1 64 subset x (i),(ii), KS 1, VIN 4.75, TE 100n
    oj = dict(TE="100n", VIN_NOM=4.75, VSTART=4.75, KS=1); oj.update(SUB)
    Q["ks1"] = [loadstep(f"S7KS1_{st}_c{a:03d}{SUF}", oj, f".step param J {a} {b} 1\n{bits('J', 6)}", f"S7-KS1 64 subset J {a}-{b}, KS 1, VIN 4.75, TE 100n",
                         stim=st, chirps_ms=0.5) for st in ("i", "ii") for a, b in chunks(0, 63, 16)]
    # ---- P2: S13-2 Zout nominal + 8 corners (+ RPCB10 1.0 mohm nominal), KS 10 / 1
    Q["zout"] = []
    for ks in (10, 1):
        o = dict(CH=0, TL="1", KS=ks, P33="{if(K<8,if(k0,25m,10m),15m)}", L5M="{if(K<8,if(k1,1.2,0.8),1)}", CS="{if(K<8,if(k2,1.0,0.8),1)}", RPCB10X="{if(K==9,1.0m,0.7m)}")
        an = LGDC.replace("{if(LD,2.0,0.6)}", "0.6").replace("{if(LD,0.67,0.22)}", "0.22") + f"""
IZB 0 VDD_1V0_RF AC 1
IZD 0 VDD_1V8_RF AC 1
.step param K 0 9 1
{bits('K', 3)}
.ac dec 100 1k 10meg
.save V(VDD_1V0_RF) V(VDD_1V8_RF)"""
        Q["zout"].append(linearise(write(f"S13_zout_KS{ks}{SUF}", o, an, f"S13-2 Zout KS={ks}: K0-7 = polymer ESR 10/25 (k0) x L5 0.8/1.2 (k1) x ceramic C 0.8/1.0 (k2); K8 nominal; K9 nominal with RPCB10 1.0 mohm", ic=False)))
    # ---- P3: S5-sw switching, KS 10, TE 1u/100n, max step 1n/0.5n, gear/trap
    SW_SAVE = ".save V(VDD_1V0_RF) V(VB2_1V0) V(VDD_1V8_RF) V(VDD_1V8_VCO) V(VDD_1V8_CLK) V(VDD_1V2) V(VDD_3V3)"
    Q["sw"] = [loadstep(f"S5sw_te{te}_{ms}_{meth}{SUF}", dict(TE=te), "", f"S5-sw switching, KS 10, TE {te}, max step {ms}, {meth}", sw=1, maxstep=ms, method=meth, save=SW_SAVE)
               for te in ("1u", "100n") for ms in ("1n", "0.5n") for meth in ("gear", "trap")]
    # ---- S0 + S5 averaged
    s0 = [".tran 0 1.5m 0 20n uic", NUM, ".step param XLD list 0 1", ".step param RPCB10X list 0.7m 1.0m",
          "I10x VDD_1V0_RF 0 PWL(0 0 10u {1.4*XLD})", "I18x VDD_1V8_RF 0 PWL(0 0 10u {0.45*XLD})", "I12x VDD_1V2 0 PWL(0 0 10u {0.7*XLD})"]
    s0 += [f".meas tran OP_{n} AVG V({n}) FROM=1.3m TO=1.5m" for n in ALLV] + [f".meas tran OP_IL{i} AVG I(VAM{i}) FROM=1.3m TO=1.5m" for i in range(4)]
    Q["s5"] = [write("S0_op" + SUF, dict(CH=0, TL="1u"), "\n".join(s0), "S0 operating point; XLD=1 chirp-ON maxima; RPCB10 0.7/1.0 mohm")]
    for st in ("i", "ii"):
        Q["s5"].append(loadstep(f"S5_avg_{st}{SUF}", {}, ".step param TE list 1u 100n\n.step param KS list 1 1.5 10", "S5 chirp load averaged, TE 1u/100n, KS 1/1.5/10", stim=st, save=FSAVE))
        Q["s5"].append(loadstep(f"S5_avg_rpcb1m0_{st}{SUF}", dict(TE="100n", RPCB10X="1.0m"), ".step param KS list 1 10", "S5 comparison RPCB10 1.0 mohm, TE 100n", stim=st, save=FSAVE))
    Q["s5"].append(loadstep(f"S6_vin{SUF}", dict(TE="100n"), ".step param VIN_NOM list 4.75 5.0 5.25\n.step param KS list 1 10", "S6 load steps vs VIN, TE 100n, KS 1/10", save=FSAVE))
    # ---- S1 start-up / inrush
    s1m = []
    for n, lo in [("VDD_3V3", 3.135), ("VDD_1V2", 1.14), ("VDD_1V0_RF", 0.95), ("VDD_1V8_RF", 1.71), ("VDD_1V8_VCO", 1.71), ("VDD_1V8_CLK", 1.71)]:
        s1m += [f".meas tran VMAX_{n} MAX V({n}) FROM=0 TO=30m", f".meas tran VATNRST_{n} FIND V({n}) WHEN V(NRESET)=1.57 RISE=1"]
    Q["s1"] = []
    for ks in (10, 1):
        for tvr in ("200u", "10m"):
            s1 = f""".tran 0 30m 0 2u
{NUM}
.step param VIN_NOM list 4.75 5.0 5.25
.step param SLEWX list 3.8k 4.4k
.save V(VDD_3V3) V(VDD_1V2) V(VB2_1V0) V(VDD_1V0_RF) V(VB3_1V8) V(VDD_1V8_RF) V(VDD_1V8_VCO) V(VDD_1V8_CLK) V(NRESET) V(VIN_5V) I(VAM0) I(VAM1) I(VAM2) I(VAM3) I(VBAR)
RQ10 VDD_1V0_RF 0 100
RQ18 VDD_1V8_RF 0 180
RQ12 VDD_1V2 0 120
RQ33 VDD_3V3 0 330
.meas tran T_3V3_OK WHEN V(VDD_3V3)=3.26 RISE=1
.meas tran T_1V0_OK WHEN V(VB2_1V0)=0.96 RISE=1
.meas tran T_1V8_OK WHEN V(VB3_1V8)=1.76 RISE=1
.meas tran T_1V2_OK WHEN V(VDD_1V2)=1.16 RISE=1
.meas tran T_PGOOD_ALL PARAM max(max(T_3V3_OK,T_1V0_OK),max(T_1V8_OK,T_1V2_OK))
.meas tran T_NRST WHEN V(NRESET)=1.57 RISE=1
.meas tran T_NRST_MARGIN PARAM T_NRST-T_PGOOD_ALL
.meas tran IL2_PK_SU MAX I(VAM2) FROM=0 TO=19m
.meas tran IL3_PK_SU MAX I(VAM3) FROM=0 TO=19m
.meas tran IL0_PK_SU MAX I(VAM0) FROM=0 TO=19m
.meas tran IL1_PK_SU MAX I(VAM1) FROM=0 TO=19m
.meas tran IIN_PK_SU MAX -I(VBAR) FROM=0 TO=19m
.meas tran T_VIN_UV WHEN V(VIN_5V)=2.75 RISE=1
.meas tran VIN5_AT_B3START FIND V(VIN_5V) WHEN I(VAM3)=0.02 RISE=1
.meas tran VIN5_AT_B2START FIND V(VIN_5V) WHEN I(VAM2)=0.02 RISE=1
.meas tran VIN5_MIN_SU MIN V(VIN_5V) FROM=1m TO=19m
""" + "\n".join(s1m)
            Q["s1"].append(write(f"S1_KS{ks}_tvr{tvr}{SUF}", dict(SS=1, D0="5m", D1="5m", D2="2m", D3=0, TL="20m", VSTART=0, TVR=tvr, KS=ks), s1,
                                 f"S1 start-up, KS={ks}, VIN 0 -> 4.75/5.0/5.25 in {tvr}, SLEW 3.8k/4.4k", ic=False))
    # ---- S7 factorial 512 x (i),(ii), KS 10, VIN 4.75, TE 100n
    of = dict(TE="100n", VIN_NOM=4.75, VSTART=4.75, KS=10); of.update(FAC)
    for st in ("i", "ii"):
        Q[f"fac_{st}"] = [loadstep(f"S7_fac_{st}_c{a:03d}{SUF}", of, f".step param IDX {a} {b} 1\n{bits('IDX', 9)}", f"S7 512 factorial IDX {a}-{b}, KS 10, VIN 4.75, TE 100n",
                                   stim=st, chirps_ms=0.5) for a, b in chunks(0, 511, 16)]
    # ---- S7 Monte Carlo 100 x (i),(ii), KS 10, VIN 5.0, TE 100n (uniform)
    mc = dict(TE="100n", VSM="{mc(1,0.02)}", CS="{mc(0.9,0.111)}", L5M="{mc(1,0.2)}", L6M="{mc(1,0.2)}", FBM="{mc(1,0.3)}", DCRM="{mc(1.15,0.13)}",
              ESRM="{mc(1.5,0.333)}", P33="{mc(17.5m,0.4286)}", P52="{mc(32.5m,0.2308)}", R5DCR="{mc(0.70m,0.1143)}", PD="{mc(17.5m,0.4286)}",
              R93X="{mc(17.5m,0.1514)}", R94X="{mc(12.5m,0.208)}", RDX="{mc(35.48m,0.0798)}")
    for st in ("i", "ii"):
        Q[f"mc_{st}"] = [loadstep(f"S7_mc_{st}_r{a:03d}{SUF}", mc, f".step param RUN {a} {b} 1", "S7 Monte Carlo (uniform), KS 10, VIN 5.0, TE 100n", stim=st, chirps_ms=0.5)
                         for a, b in chunks(1, 100, 15)]
    # ---- S13-1 loop gain: 256 corners (VSM inert in the linear model: bits 1-8 of the S7 set) x 2 loads, KS 10 and KS 1
    for ks in (10, 1):
        Q[f"lg{ks}"] = []
        o = dict(CH=0, TL="1", KS=ks, INJ2=1, INJ3=1); o.update(FAC); o["VSM"] = 1
        for a, b in chunks(0, 510, 16):  # even IDX only -> b0 = 0
            an = f"{LGDC}\n.step param LD list 0 1\n.step param IDX {a} {b} 2\n{bits('IDX', 9)}\n.ac dec 100 100 30meg\n.save V(VB2_1V0) V(FB2) V(VB3_1V8) V(FB3)"
            Q[f"lg{ks}"].append(linearise(write(f"S13_lg_KS{ks}_c{a:03d}{SUF}", o, an, f"S13-1 loop gain KS={ks}, IDX {a}-{b} even (VSM inert) x 2 loads", ic=False)))
    for k, v in Q.items(): (H / f"queue_{k}.txt").write_text(" ".join(v)); print(k, len(v))
