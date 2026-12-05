#!/usr/bin/env python3
"""SIM_003 netlist generator, rev 0.4 CD_005 (pdn_template05.cir). Derived from pdn04/gen04.py + gen04b.py (SIM_002).
Usage: python3 gen05.py -> writes all scenario netlists <name>_SIM003.cir and prints the run queue.
Stimulus (i)  = SIM_002: static load at TL=0.3 ms, first chirp 0.2 ms later (TPRE 0.2 ms); windows from 0.45 ms.
Stimulus (ii) = pre-loaded: first chirp TPRE = 2.2 ms after the static load (>= 2 ms required); main windows start 50 us
                before the first chirp; V10_MIN_ALL also covers the pre-load period from 0.45 ms."""
import re
from pathlib import Path
H = Path(__file__).parent
T = (H / "pdn_template05.cir").read_text()
SUF = "_SIM003"
DEF = dict(SW=0, SS=0, FSW="4meg", VIN_NOM=5.0, VSTART=5.0, TVR="1u", D0=0, D1=0, D2=0, D3=0, TL="0.3m", TPRE="0.2m", CH=1, TE="1u",
           TCX="89.1u", TRX="59.1u", KS=10, RIB=0.05, ESLB="0.9n", VO2=1.000, VO3=1.800, CS=1, ESRM=1, P33="15m", P52="30m",
           PD="15m", R93X="15m", R94X="15m", L5M=1, L6M=1, FBM=1, DCRM=1, R5DCR="0.78m", VSM=1, R9X=0.68, INJ2=0, INJ3=0)
IC = (".ic V(VDD_3V3)=3.3 V(VDD_1V2)=1.2 V(VB2_1V0)=1.0 V(VDD_1V0_RF)=1.0 V(VB3_1V8)=1.8 V(VDD_1V8_RF)=1.8 "
      "V(VDD_1V8_VCO)=1.8 V(VDD_1V8_CLK)=1.8 V(VIN_5V)=4.6 V(VIN_OR)=4.65 V(VIN_BARREL)=5")
NUM = ".options cshunt=1e-12 method=gear reltol=1e-4"
S10_C27 = "XC27 VB2_1V0 nd28 CAPR params: C=100u ESR={P33} ESL=1.5n\nR93 nd28 0 {R93X}"
def write(name, over, analysis, note, s10=False, fbn2="VB2_1V0", ic=True):
    p = dict(DEF); p.update(over)
    pl = [f"* ---- SIM_003 rev 0.4 CD_005 scenario: {note}"] + [f".param {k}={v}" for k, v in p.items()] + [".param KPB={2*KS} KIB={2e4*KS}"]
    s = T.replace("@@PARAMS@@", "\n".join(pl)).replace("@@ANALYSIS@@", ((IC + "\n") if ic else "") + analysis)
    if s10:  # S10 capacitance-neutral fallback J30: C28 removed; C27 moved from VDD_1V0_RF to VB2_1V0 in series with R93
        s = s.replace("@@C28@@", "* S10: removed: ")
        s = re.sub(r"^@@C27@@XC27 .*$", "* S10: C27 moved from VDD_1V0_RF to VB2_1V0 in series with R93 (fallback J30)\n" + S10_C27, s, flags=re.M)
    else:
        s = s.replace("@@C28@@", "").replace("@@C27@@", "")
    s = s.replace("{FBN2}", fbn2).replace("* pdn_template05", f"* {name}: {note}\n* pdn_template05", 1)
    (H / f"{name}.cir").write_text(s); return name

ALLV = ["VIN_BARREL", "VIN_OR", "VIN_5V", "VDD_3V3", "VDD_1V2", "VB2_1V0", "VDD_1V0_RF", "VB3_1V8", "VDD_1V8_RF", "VDD_1V8_VCO", "VDD_1V8_CLK"]
RAILS = [("V10", "VDD_1V0_RF"), ("VB2", "VB2_1V0"), ("V18", "VDD_1V8_RF"), ("VCO", "VDD_1V8_VCO"), ("CLK", "VDD_1V8_CLK"), ("V12", "VDD_1V2"), ("V33", "VDD_3V3")]
def lsmeas(t0, tend):
    m = []
    for k, n in RAILS:
        m += [f".meas tran {k}_MIN MIN V({n}) FROM={t0} TO={tend}", f".meas tran {k}_MAX MAX V({n}) FROM={t0} TO={tend}"]
    m += [f".meas tran V10_MIN_ALL MIN V(VDD_1V0_RF) FROM=0.45m TO={tend}", f".meas tran V10_PRE AVG V(VDD_1V0_RF) FROM={t0} TO={float(t0[:-1])+0.05:.4f}m",
          f".meas tran VIN5_MIN MIN V(VIN_5V) FROM=0.45m TO={tend}", f".meas tran IL2_PK MAX I(VAM2) FROM=0.45m TO={tend}", f".meas tran IL3_PK MAX I(VAM3) FROM=0.45m TO={tend}"]
    return "\n".join(m)
def pwr(c0, tend, tc=89.1e-6, n=5):
    a, b = f"{c0*1e3:.4f}m", f"{(c0+n*tc)*1e3:.4f}m"
    return f""".meas tran IIN_AVG AVG -I(VBAR) FROM={a} TO={b}
.meas tran IIN_MAX MAX -I(VBAR) FROM=0.45m TO={tend}
.meas tran P_IN AVG -V(VIN_BARREL)*I(VBAR) FROM={a} TO={b}
.meas tran P_VIN5 AVG V(VIN_5V)*I(RF1) FROM={a} TO={b}
.meas tran P_BUCKS AVG V(VDD_3V3)*I(VAM0)+V(VDD_1V2)*I(VAM1)+V(VB2_1V0)*I(VAM2)+V(VB3_1V8)*I(VAM3) FROM={a} TO={b}
.meas tran P_LOAD AVG V(VDD_1V0_RF)*(I(I10s)+I(I10c))+V(VDD_1V8_RF)*(I(I18s)+I(I18c))+V(VDD_1V8_VCO)*I(I18v)+V(VDD_1V8_CLK)*I(I18k)+V(VDD_1V2)*I(I12)+V(VDD_3V3)*I(I33) FROM={a} TO={b}
.meas tran EFF_PMIC PARAM P_BUCKS/P_VIN5
.meas tran EFF_TOTAL PARAM P_LOAD/P_IN"""
STIM = {"i": dict(TPRE="0.2m", t0="0.45m", c0=0.5e-3, dur=1.0e-3), "ii": dict(TPRE="2.2m", t0="2.45m", c0=2.5e-3, dur=1.0e-3)}
def loadstep(name, over, steps, note, stim="i", sw=0, chirps_ms=1.0, s10=False, fbn2="VB2_1V0", extra="", save=None):
    S = STIM[stim]; o = dict(SW=sw, TPRE=S["TPRE"]); o.update(over)
    tend = f"{(S['c0'] + chirps_ms*1e-3)*1e3:.4f}m"
    tc = float(str(o.get("TCX", "89.1u")).rstrip("u"))*1e-6
    tr = f".tran 0 {tend} 0 {'1n' if sw else ('200n' if ('IDX' in steps or 'RUN' in steps or 'J ' in steps) else '20n')} uic\n" + (".options method=gear reltol=1e-3" if sw else NUM)
    sv = save or (".save " + " ".join(f"V({n})" for n in ALLV) + " I(VAM0) I(VAM1) I(VAM2) I(VAM3) I(VBAR) I(RF1) I(I10s) I(I10c) I(I18s) I(I18c) I(I18v) I(I18k) I(I12) I(I33)")
    a = f"{tr}\n{steps}\n{sv}\n{lsmeas(S['t0'], tend)}\n{pwr(S['c0'], tend, tc, 6 if tc < 80e-6 else 5)}\n{extra}"
    return write(name, o, a, f"{note}; stimulus ({stim})", s10=s10, fbn2=fbn2)

def ripple(name, over, note, fsw=4e6):
    m = []
    for n in ["VB2_1V0", "VDD_1V0_RF", "VB3_1V8", "VDD_1V8_RF", "VDD_1V8_VCO", "VDD_1V8_CLK", "VDD_1V2", "VDD_3V3", "VIN_5V"]:
        m += [f".meas tran PP_{n} PP V({n}) FROM=0.35m TO=0.6m", f".meas tran AVG_{n} AVG V({n}) FROM=0.35m TO=0.6m"]
    a = (".tran 0 0.6m 0 1n uic\n.options method=gear plotwinsize=0 numdgt=15 reltol=1e-4\n"
         ".save V(VB2_1V0) V(VDD_1V0_RF) V(VB3_1V8) V(VDD_1V8_RF) V(VDD_1V8_VCO) V(VDD_1V8_CLK) V(VDD_1V2) V(VDD_3V3) V(VIN_5V)\n"
         + "\n".join(m) + f"\n.four {fsw:g} 5 200 V(VDD_1V0_RF) V(VDD_1V8_RF) V(VDD_1V8_VCO) V(VDD_1V8_CLK)")
    o = dict(SW=1, CH=0, TL="0.05m"); o.update(over)
    return write(name, o, a, note)

# 9-factor factorial (SIM_002 L5-variant set + CD_005 dampers):
# b0 VSM .98/1.02, b1 ceramic C x.8/1, b2 L5M=L6M x.8/1.2, b3 FB3/FB4 L x.7/1.3, b4 L5/L6 DCR x1/1.3 (L5 DCR 0.78 mohm max),
# b5 ceramic ESR x1/2, b6 polymer ESR lo/hi (C33/C27 10/25 mohm, C52 25/40 mohm), b7 R93/R94 x0.99/1.01, b8 C28/C29 ESR 10/25 mohm
NB = 9
BITS = "\n".join([".param b%d={floor(IDX/%d)-2*floor(IDX/%d)}" % (k, 2**k, 2**(k+1)) for k in range(NB)])
FAC = dict(VSM="{0.98+0.04*b0}", CS="{0.8+0.2*b1}", L5M="{0.8+0.4*b2}", L6M="{L5M}", FBM="{0.7+0.6*b3}", DCRM="{1+0.3*b4}",
           ESRM="{1+b5}", P33="{10m+15m*b6}", P52="{25m+15m*b6}", R93X="{15m*(0.99+0.02*b7)}", R94X="{R93X}", PD="{10m+15m*b8}")
# S7-KS1 64-corner subset: J bits -> VSM(b0), C(b1), L5/L6(b2), ceramic ESR(b5), polymer ESR(b6), C28/C29 ESR(b8)
JB = "\n".join([".param j%d={floor(J/%d)-2*floor(J/%d)}" % (k, 2**k, 2**(k+1)) for k in range(6)])
SUB = dict(VSM="{0.98+0.04*j0}", CS="{0.8+0.2*j1}", L5M="{0.8+0.4*j2}", L6M="{L5M}", ESRM="{1+j3}", P33="{10m+15m*j4}", P52="{25m+15m*j4}", PD="{10m+15m*j5}")
FSAVE = ".save V(VDD_1V0_RF) V(VB2_1V0) V(VDD_1V8_RF) V(VDD_1V8_VCO) V(VDD_1V8_CLK) V(VDD_1V2) V(VDD_3V3) V(VIN_5V) I(VAM2) I(VAM3) I(VBAR) I(RF1) I(VAM0) I(VAM1) I(I10s) I(I10c) I(I18s) I(I18c) I(I18v) I(I18k) I(I12) I(I33) V(VIN_BARREL)"

LIN = """* SIM_003 linear small-signal equivalent of BUCK in averaged mode (SW=0, SS=0, enabled, duty not clamped), as SIM_002:
* V(swn) = V(vin)*duty = ref + int + KP*(ref-fb) - RI*I(Vsen) exactly, so the loop small-signal is identical. Input current not included.
.subckt BUCKLIN vin lx fb gnd params: VO=1 RON=25m KP=20 KI=2e5 RI=0.05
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
    s = (H / f"{name}.cir").read_text().replace(".subckt CAPR", LIN + "\n.subckt CAPR", 1)
    s = re.sub(r"^(XB[0-3] VIN_5V \S+ \S+ 0) BUCK params: VO=(\S+) .*$", r"\1 BUCKLIN params: VO=\2 KP={KPB} KI={KIB} RI={RIB}", s, flags=re.M)
    (H / f"{name}.cir").write_text(s); return name
def ac_s4(name, note):
    o = dict(CH=0, TL="1"); o.update(FAC)
    an = f""".param RBS={{if(MODE==2,1e9,3m)}}
IZ10 0 VDD_1V0_RF AC {{if(MODE==1,1,0)}}
IZ18 0 VDD_1V8_RF AC {{if(MODE==1,1,0)}}
.step param MODE list 0 1
.step param IDX 0 511 1
{BITS}
.ac dec 100 1k 30meg
.save V(VDD_1V0_RF) V(VDD_1V8_RF) V(VDD_1V8_VCO) V(VDD_1V8_CLK)"""
    write(name, o, an, note, ic=False)
    s = (H / f"{name}.cir").read_text()
    for i, (out, vo) in enumerate([("VDD_3V3", 3.3), ("VDD_1V2", 1.2), ("VB2_1V0", 1.0), ("VB3_1V8", 1.8)]):
        s = re.sub(rf"^XB{i} .*$", f"* XB{i} replaced for AC (S4): ideal source + RBS 3 mohm\nVAC{i} nb{i} 0 DC {vo} AC {{1-MODE}}\nRB{i} nb{i} LX{i} {{RBS}}", s, flags=re.M)
    (H / f"{name}.cir").write_text(s)
LGDC = """* DC loads for the linearisation point: Buck2 0.6/2.0 A, Buck3 0.30/0.75 A (+VCO/CLK 0.08 A)
IDC10 VDD_1V0_RF 0 {if(LD,2.0,0.6)}
IDC18 VDD_1V8_RF 0 {if(LD,0.67,0.22)}
IDC18v VDD_1V8_VCO 0 0.05
IDC18k VDD_1V8_CLK 0 0.03
IDC12 VDD_1V2 0 0.3
IDC33 VDD_3V3 0 0.075
.step param LD list 0 1"""
def ac_lg(name, ks, steps, fac=True, fb="VB2_1V0", s10=False, note="", over=None):
    o = dict(CH=0, TL="1", SW=0, SS=0, KS=ks, INJ2=1, INJ3=1)
    if fac: o.update(FAC)
    if over: o.update(over)
    an = f"""{LGDC}
{steps}
.ac dec 100 100 30meg
.save V(VB2_1V0) V(FB2) V(VB3_1V8) V(FB3) V(VDD_1V0_RF)"""
    write(name, o, an, note, s10=s10, fbn2=fb, ic=False); return linearise(name)
def zout(name, ks):
    o = dict(CH=0, TL="1", KS=ks)
    an = """IDC10 VDD_1V0_RF 0 0.6
IDC18 VDD_1V8_RF 0 0.22
IDC18v VDD_1V8_VCO 0 0.05
IDC18k VDD_1V8_CLK 0 0.03
IDC12 VDD_1V2 0 0.3
IDC33 VDD_3V3 0 0.075
IZA 0 VB2_1V0 AC {1-P}
IZB 0 VDD_1V0_RF AC {P}
IZC 0 VB3_1V8 AC {1-P}
IZD 0 VDD_1V8_RF AC {P}
.step param P list 0 1
.ac dec 100 1k 10meg
.save V(VB2_1V0) V(VDD_1V0_RF) V(VB3_1V8) V(VDD_1V8_RF)"""
    write(name, o, an, f"S13-2 closed-loop Zout nominal, KS={ks} (P=0: 1 A at VB2_1V0 and VB3_1V8; P=1: 1 A at VDD_1V0_RF and VDD_1V8_RF)", ic=False)
    return linearise(name)
def chunks(lo, hi, n):
    return [(a, min(a+n-1, hi)) for a in range(lo, hi+1, n)]

if __name__ == "__main__":
    Q = {}
    # S0
    s0 = [".tran 0 1.5m 0 20n uic", NUM, ".step param XLD list 0 1",
          "* XLD=1 adds DC loads up to chirp-ON maxima: 1.0 V 2.0 A, 1.8 V RF 0.75 A, 1.2 V 1.0 A",
          "I10x VDD_1V0_RF 0 PWL(0 0 10u {1.4*XLD})", "I18x VDD_1V8_RF 0 PWL(0 0 10u {0.45*XLD})", "I12x VDD_1V2 0 PWL(0 0 10u {0.7*XLD})"]
    s0 += [f".meas tran OP_{n} AVG V({n}) FROM=1.3m TO=1.5m" for n in ALLV + ["nd28", "nd29"]]
    s0 += [".meas tran OP_IIN AVG -I(VBAR) FROM=1.3m TO=1.5m"] + [f".meas tran OP_IL{i} AVG I(VAM{i}) FROM=1.3m TO=1.5m" for i in range(4)]
    s0 += [".meas tran OP_DROP10 PARAM OP_VB2_1V0-OP_VDD_1V0_RF", ".meas tran OP_DROP18 PARAM OP_VB3_1V8-OP_VDD_1V8_RF"]
    Q["a"] = [write("S0_op" + SUF, dict(CH=0, TL="1u"), "\n".join(s0), "S0 operating point (settled averaged transient); XLD=1 at chirp-ON maxima")]
    # S1 start-up
    s1m = []
    for n, lo, hi in [("VDD_3V3", 3.135, 3.465), ("VDD_1V2", 1.14, 1.32), ("VDD_1V0_RF", 0.95, 1.05), ("VDD_1V8_RF", 1.71, 1.90), ("VDD_1V8_VCO", 1.71, 1.90), ("VDD_1V8_CLK", 1.71, 1.90)]:
        s1m += [f".meas tran TWIN_{n} WHEN V({n})={lo} RISE=1", f".meas tran VMAX_{n} MAX V({n}) FROM=0 TO=30m",
                f".meas tran VATNRST_{n} FIND V({n}) WHEN V(NRESET)=1.57 RISE=1", f".meas tran VMIN_POST_{n} MIN V({n}) FROM=21m TO=30m"]
    s1 = f""".tran 0 30m 0 2u
{NUM}
.step param VIN_NOM list 4.75 5.0 5.25
.save V(VDD_3V3) V(VDD_1V2) V(VB2_1V0) V(VDD_1V0_RF) V(VB3_1V8) V(VDD_1V8_RF) V(VDD_1V8_VCO) V(VDD_1V8_CLK) V(NRESET) V(DB) V(OK) V(VIN_5V) I(VAM0) I(VAM1) I(VAM2) I(VAM3) I(VBAR)
* pre-reset quiescent load of U1 [E] (about 10 mA per rail), as SIM_001/SIM_002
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
.meas tran IL0_PK_SU MAX I(VAM0) FROM=0 TO=19m
.meas tran IL1_PK_SU MAX I(VAM1) FROM=0 TO=19m
.meas tran IL2_PK_SU MAX I(VAM2) FROM=0 TO=19m
.meas tran IL3_PK_SU MAX I(VAM3) FROM=0 TO=19m
.meas tran IIN_PK_SU MAX -I(VBAR) FROM=0 TO=19m
.meas tran VIN5_MIN_SU MIN V(VIN_5V) FROM=1m TO=19m
""" + "\n".join(s1m)
    for ks in (10, 1):
        Q["a"].append(write(f"S1_startup_KS{ks}{SUF}", dict(SS=1, D0="5m", D1="5m", D2="2m", D3=0, TL="20m", VSTART=0, TVR="200u", KS=ks), s1,
                            f"S1 start-up, averaged, VIN 4.75/5.0/5.25 (0 -> VIN in 200 us), KS={ks}", ic=False))
    # AC first (S4 feeds the ripple worst-corner choice)
    ac_s4("S4_ac_fac" + SUF, "S4 AC filter H(f) (MODE 0) and pin Z (MODE 1), 512-corner factorial")
    Q["a"].append("S4_ac_fac" + SUF)
    for ks in (10, 1):
        Q["a"].append(ac_lg(f"S13_lg_KS{ks}{SUF}", ks, f".step param IDX 0 511 1\n{BITS}", note=f"S13-1 loop gain Buck2/Buck3, KS={ks}, 512 corners x 2 loads"))
        Q["a"].append(zout(f"S13_zout_KS{ks}{SUF}", ks))
    Q["a"].append(ac_lg("S11_lg_rsense" + SUF, 10, f".step param IDX 0 511 1\n{BITS}", fb="VDD_1V0_RF", note="S11 loop gain with remote sense (informative)"))
    Q["a"].append(ac_lg("S10_lg" + SUF, 10, f".step param IDX 0 255 1\n{BITS}", s10=True, note="S10 fallback J30 loop gain, KS 10, 256 corners (b8 inert)"))
    Q["a"].append(ac_lg("S10_lg_KS1" + SUF, 1, f".step param IDX 0 255 1\n{BITS}", s10=True, note="S10 fallback J30 loop gain, KS 1"))
    Q["a"].append(ac_lg("S8_lg" + SUF, 10, ".step param R93X list 1u 10m 15m 33m 47m\n.step param PD list 10m 25m", fac=False, over=dict(R94X="{R93X}"), note="S8 damper sweep loop gain, KS 10, nominal"))
    # S5 averaged, both stimuli, KS 1 / 1.5 / 10, TE 1u / 100n
    for st in ("i", "ii"):
        Q["a"].append(loadstep(f"S5_load_avg_{st}{SUF}", {}, ".step param TE list 1u 100n\n.step param KS list 1 1.5 10", "S5 chirp load, averaged, TE 1u/100n, KS 1/1.5/10", stim=st))
    Q["a"].append(loadstep("S5_load_sw" + SUF, {}, "", "S5 chirp load SWITCHING, TE 1 us, KS 10 (also S9, S12)", sw=1))
    Q["a"].append(loadstep("S5_load_sw_te100n" + SUF, dict(TE="100n"), "", "S5 chirp load SWITCHING, TE 100 ns, KS 10", sw=1))
    Q["a"].append(loadstep("S12_modeN_sw" + SUF, dict(TCX="77.0u", TRX="47u"), "", "S12 Mode N fallback chirp (period 77.0 us, ramp 47 us) SWITCHING, TE 1 us, KS 10", sw=1, chirps_ms=0.55))
    Q["a"].append(loadstep("S6_load_vin" + SUF, dict(TE="100n"), ".step param VIN_NOM list 4.75 5.0 5.25\n.step param KS list 1 10", "S6 load steps vs VIN, TE 100n, KS 1/10"))
    # ripple (nominal and VIN/fsw); worst-corner ripple runs generated later by genrip.py from S4
    for nm, ov, fs, note in (("S2_ripple_nom", {}, 4e6, "S2 ripple fsw 4.0 MHz VIN 5.0"), ("S3_ripple_f3m6", dict(FSW="3.6meg"), 3.6e6, "S3 ripple fsw 3.6 MHz"),
                             ("S3_ripple_f4m4", dict(FSW="4.4meg"), 4.4e6, "S3 ripple fsw 4.4 MHz"), ("S6_ripple_v475", dict(VIN_NOM=4.75, VSTART=4.75), 4e6, "S6 ripple VIN 4.75"),
                             ("S6_ripple_v525", dict(VIN_NOM=5.25, VSTART=5.25), 4e6, "S6 ripple VIN 5.25")):
        Q["a"].append(ripple(nm + SUF, ov, note, fs))
    # S8 damper sweep, transient (stimulus i), KS 10 and 1
    Q["a"].append(loadstep("S8_damp" + SUF, dict(TE="100n", R94X="{R93X}"), ".step param R93X list 1u 10m 15m 33m 47m\n.step param PD list 10m 25m\n.step param KS list 1 10", 
                           "S8 R93/R94 0(1 uohm)/10/15/33/47 mohm x C28/C29 ESR 10/25 mohm, nominal, TE 100n", chirps_ms=0.5))
    # S10 fallback nominal (both stimuli), S11 remote sense, S13-3 step
    for st in ("i", "ii"):
        Q["a"].append(loadstep(f"S10_nom_{st}{SUF}", dict(TE="100n"), ".step param KS list 1 10", "S10 fallback J30 nominal, TE 100n", stim=st, s10=True))
    Q["a"].append(loadstep("S11_rsense" + SUF, dict(TE="100n"), ".step param KS list 1 10", "S11 remote sense informative", fbn2="VDD_1V0_RF"))
    stp = """.step param KS list 1 10
.step param IDX list 0 2 130 255 256 511
* I10s supplies 0.6 A static; I13 makes the total 0.1 -> 2.0 -> 0.1 A
I13 VDD_1V0_RF 0 PWL(0 0 0.3m 0 {0.3m+1u} -0.5 0.6m -0.5 {0.6m+100n} 1.4 0.9m 1.4 {0.9m+100n} -0.5)
.meas tran S13_VPRE AVG V(VDD_1V0_RF) FROM=0.55m TO=0.6m
.meas tran S13_VMIN MIN V(VDD_1V0_RF) FROM=0.6m TO=0.9m
.meas tran S13_VMAX MAX V(VDD_1V0_RF) FROM=0.9m TO=1.2m
""" + BITS
    o = dict(CH=0, TL="1u", TE="100n"); o.update(FAC)
    Q["a"].append(write("S13_step" + SUF, o, ".tran 0 1.2m 0 20n uic\n" + NUM + "\n" + stp + "\n.save V(VDD_1V0_RF) V(VB2_1V0)", "S13-3 0.1 -> 2.0 A step 100 ns at VDD_1V0_RF; corners IDX 0/2/130/255/256/511"))
    # Monte Carlo (both stimuli)
    mc = dict(TE="1u", VSM="{mc(1,0.02)}", CS="{mc(0.9,0.111)}", L5M="{mc(1,0.2)}", L6M="{mc(1,0.2)}", FBM="{mc(1,0.3)}", DCRM="{mc(1.15,0.13)}",
              ESRM="{mc(1.5,0.333)}", P33="{mc(17.5m,0.4286)}", P52="{mc(32.5m,0.2308)}", R5DCR="{mc(0.70m,0.1143)}", PD="{mc(17.5m,0.4286)}", R93X="{mc(15m,0.01)}", R94X="{mc(15m,0.01)}")
    Q["b"] = []
    for st, rng in (("i", [(1, 50), (51, 100)]), ("ii", [(1, 25), (26, 50), (51, 75), (76, 100)])):
        for a, b in rng:
            Q["b"].append(loadstep(f"S7_mc_{st}_r{a}{SUF}", mc, f".step param RUN {a} {b} 1", "S7 Monte Carlo (uniform), KS 10, TE 1u, VIN 5.0", stim=st, chirps_ms=0.5, save=FSAVE))
    # factorials: S7 512 corners KS 10 (both stimuli); S10 256 corners; S7-KS1 64 subset (stimulus ii)
    Q["c"] = []
    of = dict(TE="100n", VIN_NOM=4.75, VSTART=4.75, KS=10); of.update(FAC)
    for a, b in chunks(0, 511, 32):
        Q["c"].append(loadstep(f"S7_fac_i_c{a:03d}{SUF}", of, f".step param IDX {a} {b} 1\n{BITS}", f"S7 512-corner factorial IDX {a}-{b}, KS 10, VIN 4.75, TE 100n", stim="i", chirps_ms=0.5, save=FSAVE))
    for a, b in chunks(0, 255, 32):
        Q["c"].append(loadstep(f"S10_fac_i_c{a:03d}{SUF}", of, f".step param IDX {a} {b} 1\n{BITS}", f"S10 fallback factorial IDX {a}-{b} (b8 inert), KS 10, VIN 4.75, TE 100n", stim="i", chirps_ms=0.5, s10=True, save=FSAVE))
    oj = dict(TE="100n", VIN_NOM=4.75, VSTART=4.75, KS=1); oj.update(SUB)
    for a, b in chunks(0, 63, 16):
        Q["c"].append(loadstep(f"S7KS1_sub_ii_c{a:03d}{SUF}", oj, f".step param J {a} {b} 1\n{JB}", f"S7-KS1 64-corner subset J {a}-{b}, KS 1, VIN 4.75, TE 100n", stim="ii", chirps_ms=0.5, save=FSAVE))
    for a, b in chunks(0, 511, 16):
        Q["c"].append(loadstep(f"S7_fac_ii_c{a:03d}{SUF}", of, f".step param IDX {a} {b} 1\n{BITS}", f"S7 512-corner factorial IDX {a}-{b}, KS 10, VIN 4.75, TE 100n", stim="ii", chirps_ms=0.5, save=FSAVE))
    for k, v in Q.items(): (H / f"queue_{k}.txt").write_text(" ".join(v)); print(k, len(v))
