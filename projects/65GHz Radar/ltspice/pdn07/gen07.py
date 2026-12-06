#!/usr/bin/env python3
"""SIM_005 netlist generator, rev 0.4 CD_008 (pdn_template07.cir). Structure and methods from SIM_004 gen06.py.
Stimulus (i): static load at TL=0.3 ms, first chirp TPRE 0.2 ms later; (ii): pre-loaded, TPRE 2.2 ms.
Every stepped netlist has <= 16 .step points (<= 8 for 30 ms start-up). Monte Carlo uses the SIM_004 RUN-indexed hash uniform
(LTspice mc() repeats its sequence in every file). Writes <name>_SIM005.cir and queue_<k>.txt."""
import re
from pathlib import Path
H = Path(__file__).parent
T = (H / "pdn_template07.cir").read_text()
SUF = "_SIM005"
DEF = dict(SW=0, SS=0, FSW="4meg", VIN_NOM=5.0, VSTART=5.0, TVR="1u", D0=0, D1=0, D2=0, D3=0, TL="0.3m", TPRE="0.2m", CH=1, TE="1u",
           TCX="89.1u", TRX="59.1u", KS=10, RIB=0.05, ESLB="0.9n", VO2=1.000, VO3=1.800, CS=1, ESRM=1, P33="15m", P52="30m",
           PD="15m", R93X="15m", R94X="10m", R100X="10m", RDX="33m", RPCB10X="0.5m", SLEWX="3.8k", L5M=1, L6M=1, FBM=1, DCRM=1, R5DCR="0.78m",
           VSM=1, R9X=0.68, INJ1=0, INJ2=0, INJ3=0)
IC = (".ic V(VDD_3V3)=3.3 V(VDD_1V2)=1.2 V(VB2_1V0)=1.0 V(VDD_1V0_RF)=1.0 V(VB3_1V8)=1.8 V(VDD_1V8_RF)=1.8 "
      "V(VDD_1V8_VCO)=1.8 V(VDD_1V8_CLK)=1.8 V(VIN_5V)=4.6 V(VIN_OR)=4.65 V(VIN_BARREL)=5")
NUM = ".options cshunt=1e-12 method=gear reltol=1e-4"
def write(name, over, analysis, note, ic=True):
    p = dict(DEF); p.update(over)
    pl = [f"* ---- SIM_005 rev 0.4 CD_008 scenario: {note}"] + [f".param {k}={v}" for k, v in p.items()] + [".param KPB={2*KS} KIB={2e4*KS}"]
    s = T.replace("@@PARAMS@@", "\n".join(pl)).replace("@@ANALYSIS@@", ((IC + "\n") if ic else "") + analysis)
    s = s.replace("* pdn_template07", f"* {name}: {note}\n* pdn_template07", 1)
    (H / f"{name}.cir").write_text(s); return name
ALLV = ["VIN_BARREL", "VIN_OR", "VIN_5V", "VDD_3V3", "VDD_1V2", "VB2_1V0", "VDD_1V0_RF", "VB3_1V8", "VDD_1V8_RF", "VDD_1V8_VCO", "VDD_1V8_CLK"]
RAILS = [("V10", "VDD_1V0_RF"), ("VB2", "VB2_1V0"), ("V18", "VDD_1V8_RF"), ("VCO", "VDD_1V8_VCO"), ("CLK", "VDD_1V8_CLK"), ("V12", "VDD_1V2"), ("V33", "VDD_3V3")]
def lsmeas(t0, tend):
    m = []
    for k, n in RAILS:
        m += [f".meas tran {k}_MIN MIN V({n}) FROM={t0} TO={tend}", f".meas tran {k}_MAX MAX V({n}) FROM={t0} TO={tend}"]
    m += [f".meas tran V10_MIN_ALL MIN V(VDD_1V0_RF) FROM=0.45m TO={tend}", f".meas tran VIN5_MIN MIN V(VIN_5V) FROM=0.45m TO={tend}",
          f".meas tran V12_MIN_ALL MIN V(VDD_1V2) FROM=0.45m TO={tend}", f".meas tran V12_MAX_ALL MAX V(VDD_1V2) FROM=0.45m TO={tend}",
          f".meas tran IL1_PK MAX I(VAM1) FROM=0.45m TO={tend}", f".meas tran IL2_PK MAX I(VAM2) FROM=0.45m TO={tend}", f".meas tran IL3_PK MAX I(VAM3) FROM=0.45m TO={tend}"]
    return "\n".join(m)
def pwr(c0, tend, tc=89.1e-6, n=5):
    a, b = f"{c0*1e3:.4f}m", f"{(c0+n*tc)*1e3:.4f}m"
    return f""".meas tran IIN_AVG AVG -I(VBAR) FROM={a} TO={b}
.meas tran IIN_MAX MAX -I(VBAR) FROM=0.45m TO={tend}
.meas tran P_IN AVG -V(VIN_BARREL)*I(VBAR) FROM={a} TO={b}
.meas tran P_VIN5 AVG V(VIN_5V)*I(RF1) FROM={a} TO={b}
.meas tran P_BUCKS AVG V(VDD_3V3)*I(VAM0)+V(VDD_1V2)*I(VAM1)+V(VB2_1V0)*I(VAM2)+V(VB3_1V8)*I(VAM3) FROM={a} TO={b}
.meas tran P_LOAD AVG V(VDD_1V0_RF)*(I(I10s)+I(I10c))+V(VDD_1V8_RF)*(I(I18s)+I(I18c))+V(VDD_1V8_VCO)*I(I18v)+V(VDD_1V8_CLK)*I(I18k)+V(VDD_1V2)*I(I12)+V(VDD_3V3)*I(I33) FROM={a} TO={b}
.meas tran P_L10 AVG V(VDD_1V0_RF)*(I(I10s)+I(I10c)) FROM={a} TO={b}
.meas tran P_L18 AVG V(VDD_1V8_RF)*(I(I18s)+I(I18c))+V(VDD_1V8_VCO)*I(I18v)+V(VDD_1V8_CLK)*I(I18k) FROM={a} TO={b}
.meas tran P_L12 AVG V(VDD_1V2)*I(I12) FROM={a} TO={b}
.meas tran P_L33 AVG V(VDD_3V3)*I(I33) FROM={a} TO={b}
.meas tran EFF_PMIC PARAM P_BUCKS/P_VIN5
.meas tran EFF_TOTAL PARAM P_LOAD/P_IN"""
STIM = {"i": dict(TPRE="0.2m", t0="0.45m", c0=0.5e-3), "ii": dict(TPRE="2.2m", t0="2.45m", c0=2.5e-3)}
FSAVE = ".save V(VDD_1V0_RF) V(VB2_1V0) V(VDD_1V8_RF) V(VDD_1V8_VCO) V(VDD_1V8_CLK) V(VDD_1V2) V(VDD_3V3) V(VIN_5V) I(VAM1) I(VAM2) I(VAM3)"
PSAVE = (".save " + " ".join(f"V({n})" for n in ALLV) + " I(VAM0) I(VAM1) I(VAM2) I(VAM3) I(VBAR) I(RF1) I(I10s) I(I10c) I(I18s) I(I18c) I(I18v) I(I18k) I(I12) I(I33)")
def loadstep(name, over, steps, note, stim="i", sw=0, chirps_ms=1.0, maxstep=None, method="gear", extra="", save=FSAVE, power=False):
    S = STIM[stim]; o = dict(SW=sw, TPRE=S["TPRE"]); o.update(over)
    tend = f"{(S['c0'] + chirps_ms*1e-3)*1e3:.4f}m"
    ms = maxstep or ("1n" if sw else ("200n" if any(x in steps for x in ("IDX", "RUN", "J ")) else "20n"))
    opt = (f".options method={method} reltol=1e-3 plotwinsize=0" if sw else NUM)
    tc = float(str(o.get("TCX", "89.1u")).rstrip("u"))*1e-6
    pw = ("\n" + pwr(S["c0"], tend, tc, 6 if tc < 80e-6 else 5)) if power else ""
    a = f".tran 0 {tend} 0 {ms} uic\n{opt}\n{steps}\n{save}\n{lsmeas(S['t0'], tend)}{pw}\n{extra}"
    return write(name, o, a, f"{note}; stimulus ({stim})")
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
    s = (H / f"{name}.cir").read_text().replace(".subckt CAPR", "* SIM_005 linear small-signal BUCK (as SIM_002/003/004)\n" + LIN + "\n.subckt CAPR", 1)
    s = re.sub(r"^(XB[0-3] VIN_5V \S+ \S+ 0) BUCK params: VO=(\S+) .*$", r"\1 BUCKLIN params: VO=\2 KP={KPB} KI={KIB} RI={RIB}", s, flags=re.M)
    (H / f"{name}.cir").write_text(s); return name
def bits(var, n): return "\n".join([".param %s%d={floor(%s/%d)-2*floor(%s/%d)}" % (var[0].lower(), k, var, 2**k, var, 2**(k+1)) for k in range(n)])
# S7 512-corner factorial (9 bits, SIM_004 set; CD_008 parts folded into existing bits as the handoff asks):
# b0 VSM .98/1.02 | b1 ceramic C x.8/1 | b2 L5,L6 x.8/1.2 and FB3/FB4 x.7/1.3 | b3 L5/L6 DCR x1/1.3 | b4 ceramic ESR x1/2
# b5 polymer ESR C27/C33/C42/C43/C44 10/25 mohm, C52 25/40 | b6 R93/R94/R100 x0.99 / x1.01+5 mohm layout | b7 C28/C29/C79 ESR 10/25 | b8 R95-R99 33x0.99 / 33x1.01+5 mohm
FAC = dict(VSM="{0.98+0.04*i0}", CS="{0.8+0.2*i1}", L5M="{0.8+0.4*i2}", L6M="{L5M}", FBM="{0.7+0.6*i2}", DCRM="{1+0.3*i3}",
           ESRM="{1+i4}", P33="{10m+15m*i5}", P52="{25m+15m*i5}", R93X="{15m*(0.99+0.02*i6)+5m*i6}", R94X="{10m*(0.99+0.02*i6)+5m*i6}",
           R100X="{10m*(0.99+0.02*i6)+5m*i6}", PD="{10m+15m*i7}", RDX="{33m*(0.99+0.02*i8)+5m*i8}")
# S7-KS1 128 subset: VSM j0, ceramic C j1, L5(=L6) j2, polymer ESR j3, C28/C29/C79 ESR j4, R95-R99 and R100 j5, NEW j6 = ceramic ESR x2 AND L5/L6 DCR x1.3
SUB = dict(VSM="{0.98+0.04*j0}", CS="{0.8+0.2*j1}", L5M="{0.8+0.4*j2}", L6M="{L5M}", P33="{10m+15m*j3}", P52="{25m+15m*j3}", PD="{10m+15m*j4}",
           RDX="{33m*(0.99+0.02*j5)+5m*j5}", R100X="{10m*(0.99+0.02*j5)+5m*j5}", ESRM="{1+j6}", DCRM="{1+0.3*j6}")
def chunks(lo, hi, n, inc=1): return [(a, min(a+(n-1)*inc, hi)) for a in range(lo, hi+1, n*inc)]
def hu(k, a, t):  # SIM_004 RUN-indexed hash uniform a*(1+t*(2u-1)), distinct per parameter k
    s = f"sin(RUN*12.9898+{k}*78.233)*43758.5453"
    return "{%s*(1+%s*(2*(%s-floor(%s))-1))}" % (a, t, s, s)
LGDC = """IDC10 VDD_1V0_RF 0 {if(LD,2.0,0.6)}
IDC18 VDD_1V8_RF 0 {if(LD,0.67,0.22)}
IDC18v VDD_1V8_VCO 0 0.05
IDC18k VDD_1V8_CLK 0 0.03
IDC12 VDD_1V2 0 {if(LD,1.0,0.3)}
IDC33 VDD_3V3 0 0.075"""
LGSAVE = ".save V(VDD_1V2) V(FB1) V(VB2_1V0) V(FB2) V(VB3_1V8) V(FB3)"
def lgfile(name, o, steps, note):
    an = f"{LGDC}\n{steps}\n.ac dec 100 100 30meg\n{LGSAVE}"
    return linearise(write(name, o, an, note, ic=False))
def ripple(name, over, note, fsw=4e6, steps="", extra_par=""):
    m = []
    for n in ["VB2_1V0", "VDD_1V0_RF", "VB3_1V8", "VDD_1V8_RF", "VDD_1V8_VCO", "VDD_1V8_CLK", "VDD_1V2", "VDD_3V3", "VIN_5V"]:
        m += [f".meas tran PP_{n} PP V({n}) FROM=0.35m TO=0.6m", f".meas tran AVG_{n} AVG V({n}) FROM=0.35m TO=0.6m"]
    a = (extra_par + ".tran 0 0.6m 0 1n uic\n.options method=gear plotwinsize=0 numdgt=15 reltol=1e-4\n"
         ".save V(VB2_1V0) V(VDD_1V0_RF) V(VB3_1V8) V(VDD_1V8_RF) V(VDD_1V8_VCO) V(VDD_1V8_CLK) V(VDD_1V2) V(VDD_3V3) V(VIN_5V)\n"
         + "\n".join(m) + f"\n.four {fsw:g} 5 200 V(VDD_1V0_RF) V(VDD_1V8_RF) V(VDD_1V8_VCO) V(VDD_1V8_CLK) V(VDD_1V2)")
    o = dict(SW=1, CH=0, TL="0.05m"); o.update(over)
    return write(name, o, a, note)
if __name__ == "__main__":
    Q = {}
    # ---- S0 + S5 averaged (+S6 VIN, + S9 averaged power)
    s0 = [".tran 0 1.5m 0 20n uic", NUM, ".step param XLD list 0 1", ".step param RPCB10X list 0.5m 0.7m",
          "I10x VDD_1V0_RF 0 PWL(0 0 10u {1.4*XLD})", "I18x VDD_1V8_RF 0 PWL(0 0 10u {0.45*XLD})", "I12x VDD_1V2 0 PWL(0 0 10u {0.7*XLD})"]
    s0 += [f".meas tran OP_{n} AVG V({n}) FROM=1.3m TO=1.5m" for n in ALLV] + [f".meas tran OP_IL{i} AVG I(VAM{i}) FROM=1.3m TO=1.5m" for i in range(4)]
    Q["s5"] = [write("S0_op" + SUF, dict(CH=0, TL="1u"), "\n".join(s0), "S0 operating point; XLD=1 chirp-ON maxima; RPCB10 0.5 (CD_008) / 0.7 mohm (CD_007 comparison)")]
    for st in ("i", "ii"):
        Q["s5"].append(loadstep(f"S5_avg_{st}{SUF}", {}, ".step param TE list 1u 100n\n.step param KS list 1 1.5 10", "S5 chirp load averaged, TE 1u/100n, KS 1/1.5/10", stim=st, save=PSAVE, power=True))
    Q["s5"].append(loadstep(f"S6_vin{SUF}", dict(TE="100n"), ".step param VIN_NOM list 4.75 5.0 5.25\n.step param KS list 1 10", "S6 load steps vs VIN, TE 100n, KS 1/10", save=PSAVE, power=True))
    # ---- S1 start-up / inrush (6 steps per file)
    s1m = []
    for n in ("VDD_3V3", "VDD_1V2", "VDD_1V0_RF", "VDD_1V8_RF", "VDD_1V8_VCO", "VDD_1V8_CLK"):
        s1m += [f".meas tran VMAX_{n} MAX V({n}) FROM=0 TO=30m", f".meas tran VATNRST_{n} FIND V({n}) WHEN V(NRESET)=1.57 RISE=1"]
    s1m += [".meas tran V10_PRE MAX V(VDD_1V0_RF)*(1-u(V(NRESET)-1.57)) FROM=0 TO=30m", ".meas tran V10_POSTMAX MAX V(VDD_1V0_RF)*u(V(NRESET)-1.57) FROM=0 TO=30m",
            ".meas tran V10_POSTMIN MIN V(VDD_1V0_RF)+5*(1-u(V(NRESET)-1.57)) FROM=0 TO=30m", ".meas tran V12_MAXALL MAX V(VDD_1V2) FROM=0 TO=30m"]
    S1BODY = """.tran 0 30m 0 2u
{NUM}
{STEPS}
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
.meas tran VIN5_MIN_SU MIN V(VIN_5V) FROM=1m TO=19m
"""
    Q["s1"] = []
    S1O = dict(SS=1, D0="5m", D1="5m", D2="2m", D3=0, TL="20m", VSTART=0)
    for ks in (10, 1):
        for tvr in ("200u", "10m"):
          for vin in ("4.75", "5.0", "5.25"):
            st = ".step param SLEWX list 3.8k 4.4k"
            Q["s1"].append(write(f"S1_KS{ks}_tvr{tvr}_v{vin}{SUF}", dict(S1O, TVR=tvr, KS=ks, VIN_NOM=vin), S1BODY.replace("{NUM}", NUM).replace("{STEPS}", st) + "\n".join(s1m),
                                 f"S1 start-up, KS={ks}, VIN 0 -> {vin} in {tvr}, SLEW 3.8k/4.4k", ic=False))
    st = ".step param KS list 1 10"
    Q["s1"].append(write(f"S1_maxC{SUF}", dict(S1O, TVR="200u", VIN_NOM=5.25, SLEWX="4.4k", CS=1, P33="10m", PD="10m", P52="25m"),
                         S1BODY.replace("{NUM}", NUM).replace("{STEPS}", st) + "\n".join(s1m), "S1 start-up max C: ceramic C x1.0, polymer ESR 10 mohm (C27/C33/C42-C44, C28/C29/C79), VIN 5.25 in 200u, SLEW 4.4k, KS 1/10", ic=False))
    # ---- S13-1 loop gain: 256 corners (VSM inert in the linear model: even IDX) x 2 loads, KS 10 and KS 1, Buck1/2/3 injected together
    for ks in (10, 1):
        o = dict(CH=0, TL="1", KS=ks, INJ1=1, INJ2=1, INJ3=1); o.update(FAC); o["VSM"] = 1
        Q[f"lg{ks}"] = [lgfile(f"S13_lg_KS{ks}_c{a:03d}{SUF}", o, f".step param LD list 0 1\n.step param IDX {a} {b} 2\n{bits('IDX', 9)}",
                               f"S13-1 loop gain Buck1/2/3 KS={ks}, IDX {a}-{b} even (VSM inert) x 2 loads (Buck1 0.3/1.0 A)") for a, b in chunks(0, 510, 8, 2)]
    # ---- S13-2 Zout nominal + 8 corners (+ RPCB10 0.7 mohm comparison), KS 10 / 1; VDD_1V2 added
    Q["zout"] = []
    for ks in (10, 1):
        o = dict(CH=0, TL="1", KS=ks, P33="{if(K<8,if(k0,25m,10m),15m)}", PD="{if(K<8,if(k0,25m,10m),15m)}", L5M="{if(K<8,if(k1,1.2,0.8),1)}",
                 CS="{if(K<8,if(k2,1.0,0.8),1)}", RPCB10X="{if(K==9,0.7m,0.5m)}")
        an = LGDC.replace("{if(LD,2.0,0.6)}", "0.6").replace("{if(LD,0.67,0.22)}", "0.22").replace("{if(LD,1.0,0.3)}", "0.3") + f"""
IZB 0 VDD_1V0_RF AC 1
IZD 0 VDD_1V8_RF AC 1
IZC 0 VDD_1V2 AC 1
.step param K 0 9 1
{bits('K', 3)}
.ac dec 100 1k 10meg
.save V(VDD_1V0_RF) V(VDD_1V8_RF) V(VDD_1V2)"""
        Q["zout"].append(linearise(write(f"S13_zout_KS{ks}{SUF}", o, an, f"S13-2 Zout KS={ks}: K0-7 = polymer ESR (all polymers incl. C28/C29/C79) 10/25 (k0) x L5 0.8/1.2 (k1) x ceramic C 0.8/1.0 (k2); K8 nominal; K9 nominal with RPCB10 0.7 mohm", ic=False)))
    # ---- S7-KS1: VSM 1.00 (64 corners: J even, j0 inert) and VSM 0.98/1.02 (128), stimuli (i),(ii), KS 1, VIN 4.75, TE 100n
    oj = dict(TE="100n", VIN_NOM=4.75, VSTART=4.75, KS=1); oj.update(SUB)
    oj1 = dict(oj, VSM=1)
    Q["ks1v1"] = [loadstep(f"S7KS1v1_{st}_c{a:03d}{SUF}", oj1, f".step param J {a} {b} 2\n{bits('J', 7)}", f"S7-KS1 VSM 1.00, 64 corners J {a}-{b} even, KS 1, VIN 4.75, TE 100n",
                           stim=st, chirps_ms=0.5) for st in ("i", "ii") for a, b in chunks(0, 126, 8, 2)]
    Q["ks1"] = [loadstep(f"S7KS1_{st}_c{a:03d}{SUF}", oj, f".step param J {a} {b} 1\n{bits('J', 7)}", f"S7-KS1 VSM 0.98/1.02, 128 corners J {a}-{b}, KS 1, VIN 4.75, TE 100n",
                         stim=st, chirps_ms=0.5) for st in ("i", "ii") for a, b in chunks(0, 127, 8)]
    # ---- S8 damper sensitivity (loop gain, KS 10 unless noted): R100 x C79 ESR; R95-R99; R94
    Q["s8"] = []
    for cs in ("0.8", "1.0"):
        Q["s8"].append(lgfile(f"S8_lg_R100_cs{cs}{SUF}", dict(CH=0, TL="1", INJ1=1, INJ2=1, INJ3=1, CS=cs), ".step param LD list 0 1\n.step param R100X list 5m 10m 15m 20.15m\n.step param PD list 10m 25m",
                              f"S8 R100 5/10/15/20.15 mohm x C79/C28/C29 ESR 10/25 x 2 loads, ceramic C x{cs}, KS 10"))
    Q["s8"].append(lgfile(f"S8_lg_R100_KS1{SUF}", dict(CH=0, TL="1", INJ1=1, INJ2=1, INJ3=1, KS=1), ".step param LD list 0 1\n.step param R100X list 5m 10m 15m 20.15m\n.step param PD list 10m 25m",
                          "S8 R100 sweep, KS 1, ceramic C x1.0"))
    Q["s8"].append(lgfile(f"S8_lg_RDX{SUF}", dict(CH=0, TL="1", INJ1=1, INJ2=1, INJ3=1), ".step param LD list 0 1\n.step param RDX list 22m 33m 47m\n.step param P33 list 10m 25m",
                          "S8 R95-R99 22/33/47 mohm x polymer ESR 10/25, KS 10"))
    Q["s8"].append(lgfile(f"S8_lg_R94{SUF}", dict(CH=0, TL="1", INJ1=1, INJ2=1, INJ3=1, CS=1.0), ".step param LD list 0 1\n.step param R94X list 5m 10m 15m 20.15m\n.step param PD list 10m 25m",
                          "S8 R94 5/10/15/20.15 mohm x C29 ESR 10/25, KS 10"))
    oz = dict(CH=0, TL="1", KS=10)
    an = LGDC.replace("{if(LD,2.0,0.6)}", "0.6").replace("{if(LD,0.67,0.22)}", "0.22").replace("{if(LD,1.0,0.3)}", "0.3") + """
IZB 0 VDD_1V0_RF AC 1
IZC 0 VDD_1V2 AC 1
.step param RDX list 22m 33m 47m
.step param R100X list 5m 20.15m
.step param KS list 1 10
.ac dec 100 1k 10meg
.save V(VDD_1V0_RF) V(VDD_1V2)"""
    Q["s8"].append(linearise(write(f"S8_zout{SUF}", oz, an, "S8 Zout vs R95-R99 22/33/47 and R100 5/20.15 mohm, KS 1/10", ic=False)))
    Q["s8"].append(loadstep(f"S8_tr_KS1{SUF}", dict(TE="100n", VIN_NOM=4.75, VSTART=4.75, KS=1, CS=0.8), ".step param RDX list 22m 33m 47m\n.step param R100X list 5m 10m 15m 20.15m",
                            "S8 transient KS 1 (i), ceramic C x0.8: R95-R99 22/33/47 x R100 5/10/15/20.15 mohm", chirps_ms=0.5))
    # ---- S7 factorial 512 x (i),(ii), KS 10, VIN 4.75, TE 100n
    of = dict(TE="100n", VIN_NOM=4.75, VSTART=4.75, KS=10); of.update(FAC)
    for st in ("i", "ii"):
        Q[f"fac_{st}"] = [loadstep(f"S7_fac_{st}_c{a:03d}{SUF}", of, f".step param IDX {a} {b} 1\n{bits('IDX', 9)}", f"S7 512 factorial IDX {a}-{b}, KS 10, VIN 4.75, TE 100n",
                                   stim=st, chirps_ms=0.5) for a, b in chunks(0, 511, 16)]
    # ---- S7 Monte Carlo 100 x (i),(ii), KS 10, VIN 5.0, TE 100n (hash uniform)
    mc = dict(TE="100n", CS=hu(1, 0.9, 0.111), ESRM=hu(2, 1.5, 0.333), P33=hu(3, "17.5m", 0.4286), P52=hu(4, "32.5m", 0.2308), PD=hu(5, "17.5m", 0.4286),
              R93X=hu(6, "17.5m", 0.1514), R94X=hu(7, "12.5m", 0.208), RDX=hu(8, "35.48m", 0.0798), L5M=hu(9, 1, 0.2), L6M=hu(10, 1, 0.2), FBM=hu(11, 1, 0.3),
              DCRM=hu(12, 1.15, 0.13), R5DCR=hu(13, "0.70m", 0.1143), VSM=hu(14, 1, 0.02), R100X=hu(15, "12.5m", 0.208))
    for st in ("i", "ii"):
        Q[f"mc_{st}"] = [loadstep(f"S7_mc_{st}_r{a:03d}{SUF}", mc, f".step param RUN {a} {b} 1", "S7 Monte Carlo (hash uniform), KS 10, VIN 5.0, TE 100n", stim=st, chirps_ms=0.5)
                         for a, b in chunks(1, 100, 10)]
    # ---- S4 AC transfer (ideal buck sources + 3 mohm), 256 unique corners (VSM inert)
    Q["s4"] = []
    for a, b in chunks(0, 510, 16, 2):
        o = dict(CH=0, TL="1"); o.update(FAC); o["VSM"] = 1
        an = f".step param IDX {a} {b} 2\n{bits('IDX', 9)}\n.ac dec 100 1k 30meg\n.save V(VDD_1V0_RF) V(VDD_1V8_RF) V(VDD_1V8_VCO) V(VDD_1V8_CLK) V(VDD_1V2)"
        nm = f"S4_ac_c{a:03d}{SUF}"; write(nm, o, an, f"S4 AC filter transfer H(f), IDX {a}-{b} even", ic=False)
        s = (H / f"{nm}.cir").read_text()
        for i, vo in enumerate((3.3, 1.2, 1.0, 1.8)):
            s = re.sub(rf"^XB{i} .*$", f"* XB{i} replaced for AC (S4): ideal source + 3 mohm\nVAC{i} nb{i} 0 DC {vo} AC 1\nRB{i} nb{i} LX{i} 3m", s, flags=re.M)
        (H / f"{nm}.cir").write_text(s); Q["s4"].append(nm)
    # ---- S2/S3/S6 ripple (switching)
    Q["rip"] = [ripple(nm + SUF, ov, note, fs) for nm, ov, fs, note in (
        ("S2_ripple_nom", {}, 4e6, "S2 ripple fsw 4.0 MHz VIN 5.0"), ("S3_ripple_f3m6", dict(FSW="3.6meg"), 3.6e6, "S3 ripple fsw 3.6 MHz"),
        ("S3_ripple_f4m4", dict(FSW="4.4meg"), 4.4e6, "S3 ripple fsw 4.4 MHz"), ("S6_ripple_v475", dict(VIN_NOM=4.75, VSTART=4.75), 4e6, "S6 ripple VIN 4.75"),
        ("S6_ripple_v525", dict(VIN_NOM=5.25, VSTART=5.25), 4e6, "S6 ripple VIN 5.25"))]
    Q["rip"].append(ripple("S7rip_wc" + SUF, dict(VIN_NOM=5.25, VSTART=5.25, FSW="4.4meg", CS=0.8, ESRM=2, L5M=0.8, L6M=0.8, FBM=0.7, P33="10m", P52="25m", PD="10m"),
                           "S7-rip source-worst corner, VIN 5.25, fsw 4.4 MHz", 4.4e6))
    # ---- S12 / S5-sw / S9: switching chirp runs, KS 10, TE 1u, 1 ns gear
    Q["sw"] = [loadstep(f"S12_norm_sw{SUF}", {}, "", "S12/S5-sw/S9 chirp load SWITCHING, TE 1 us, KS 10, 1 ns gear", sw=1, save=PSAVE, power=True),
               loadstep(f"S12_modeN_sw{SUF}", dict(TCX="77.0u", TRX="47u"), "", "S12 Mode N fallback chirp (77.0/47 us) SWITCHING, TE 1 us, KS 10", sw=1, chirps_ms=0.55, save=PSAVE, power=True)]
    # ---- S13-3 steps: 1.0 V 0.1->2.0->0.1 A at 0.6/0.9 ms, 1.2 V 0.3->1.0->0.3 A at 1.3/1.6 ms; 100 ns edges
    STP = """I13 VDD_1V0_RF 0 PWL(0 0.1 0.6m 0.1 {0.6m+100n} 2.0 0.9m 2.0 {0.9m+100n} 0.1)
I14 VDD_1V2 0 PWL(0 0.3 1.3m 0.3 {1.3m+100n} 1.0 1.6m 1.0 {1.6m+100n} 0.3)
I15 VDD_1V8_RF 0 0.3
.meas tran S13_V10MIN MIN V(VDD_1V0_RF) FROM=0.6m TO=0.9m
.meas tran S13_V10MAX MAX V(VDD_1V0_RF) FROM=0.9m TO=1.2m
.meas tran S13_V12MIN MIN V(VDD_1V2) FROM=1.3m TO=1.6m
.meas tran S13_V12MAX MAX V(VDD_1V2) FROM=1.6m TO=1.9m
.save V(VDD_1V0_RF) V(VB2_1V0) V(VDD_1V2)
"""
    Q["s13s"] = [write(f"S13_step_nom{SUF}", dict(CH=0, TL="1"), ".tran 0 1.9m 0 20n uic\n" + NUM + "\n.step param KS list 1 10\n" + STP, "S13-3 steps, nominal, KS 1/10"),
                 write(f"S13_step_cor{SUF}", dict(dict(CH=0, TL="1"), **FAC), ".tran 0 1.9m 0 20n uic\n" + NUM + "\n.step param KS list 1 10\n.step param IDX list 0 130 381 511\n" + bits("IDX", 9) + "\n" + STP,
                       "S13-3 steps, corners IDX 0/130/381/511, KS 1/10")]
    for k, v in Q.items(): (H / f"queue_{k}.txt").write_text(" ".join(v)); print(k, len(v))
