#!/usr/bin/env python3
"""SIM_010 netlist generator (gen11.py of SIM_009 adapted to CD_018 pdn.cir, sha256 f2179c572a41...): NRESET supervisor variants.
Changes vs gen11: DC0/PGUV0 params; VT3N=0.1 workaround dropped (CD_018 XU6C/XU7 inert unless selected); startup() TO={tend} bug fixed
(f-string, literal end time) and .tran ... uic; S3 G30 (VT3N=2.79) added to S9-2/S9-3/S9-4; S9-4 a/b/e per CD_018 handoff.
Template pdn_template12.cir (mktemplate12.py = SIM_008 mktemplate10 method, parameterisation only; supervisor subckts untouched).
Variant Vb copper. Single-point netlists only (asserted, no .step). Methods/stimuli/corner sets from SIM_008 gen08/gen10.
Usage: gen11.py <set>  (prints the queue of netlist names). Sets: s0 s1a s1b s1c s1d s1e s2 s2tl s3 s3ch s4 s4g30 s6
Supervisor corners: Kimm SDLY0 STH2, Ktyp 1/1, Kslow 2/0, Krel 2/2."""
import sys, re
from pathlib import Path
H = Path(__file__).parent
T = (H / "pdn_template12.cir").read_text()
SUF = "_SIM010"
VB = dict(RS1=0, RS2=0, RPCB10V="0.289m", RPCB12V="0.85m")
DEF = dict(SW=0, SS=0, FSW="4meg", VIN_NOM=5.0, VSTART=5.0, TVR="1u", D0=0, D1=0, D2=0, D3=0, TL="0.3m", TPRE="0.2m", CH=1, TE="1u",
           TCX="89.1u", TRX="59.1u", KS=10, RIB=0.05, ESLB="0.9n", VO2=1.000, VO3=1.800, CS=1, ESRM=1, P33="15m", P52="30m",
           PD="15m", R93X="15m", R94X="10m", R100X="10m", RDX="33m", SLEWX="3.8k", L5M=1, L6M=1, FBM=1, DCRM=1, R5DCR="0.78m",
           VSM=1, R9X=0.68, INJ1=0, INJ2=0, INJ3=0, LCUX="1f", RSNS="50m", TDG="7u",
           SUPV=0, SDLY=1, STH=1, S3G18=0, VT3N=3.07, SINIT=1, DC0=1, PGUV0=0.04,
           FT=1, FTR=2, FRMP="1u", FK0=1, FKR0=1, FK1=1, FKR1=1, FK2=1, FKR2=1, FK3=1, FKR3=1)
K = {"Kimm": (0, 2), "Ktyp": (1, 1), "Kslow": (2, 0), "Krel": (2, 2), "Kd0": (0, 1), "Kd2": (2, 1)}
IC = (".ic V(VDD_3V3)=3.3 V(VDD_1V2)=1.2 V(VB1_1V2)=1.2 V(FB_B1_S)=1.2 V(FB_B2_S)=1.0 V(VB2_1V0)=1.0 V(VDD_1V0_RF)=1.0 V(VB3_1V8)=1.8 V(VDD_1V8_RF)=1.8 "
      "V(VDD_1V8_VCO)=1.8 V(VDD_1V8_CLK)=1.8 V(VIN_5V)=4.6 V(VIN_OR)=4.65 V(VIN_BARREL)=5\n"
      ".ic V(DB)=20m V(NRESET)=3.3 V(PMIC_PGOOD)=3.3 V(SUP_MR)=3.3")
NUM = ".options cshunt=1e-12 method=gear reltol=1e-4"
SAVE = (".save V(NRESET) V(PMIC_PGOOD) V(SUP_SENSE1) V(SUP_SENSE2) V(SUP_MR) V(VDD_3V3) V(VDD_1V8_RF) V(VDD_1V0_RF) V(VDD_1V2) V(FB_B2_S) "
        "V(FB_B1_S) V(VB3_1V8) V(OK) V(DB) V(NG) V(VIN_5V)")
def bits(var, n): return "\n".join([".param %s%d={floor(%s/%d)-2*floor(%s/%d)}" % (var[0].lower(), k, var, 2**k, var, 2**(k+1)) for k in range(n)])
SUB = dict(VSM="1", CS="{0.8+0.2*j1}", L5M="{0.8+0.4*j2}", L6M="{L5M}", P33="{10m+15m*j3}", P52="{25m+15m*j3}", PD="{10m+15m*j4}",
           RDX="{33m*(0.99+0.02*j5)+5m*j5}", R100X="{10m*(0.99+0.02*j5)+5m*j5}", ESRM="{1+j6}", DCRM="{1+0.3*j6}")
def ksn(ks): return ("%g" % ks).replace(".", "p")
def supn(sv, g18=0, vt=3.07): return f"S{sv}" + ("G18" if g18 else "") + ("G30" if sv == 3 and abs(vt - 2.79) < 1e-6 else "")
def write(name, over, analysis, note, ic=True):
    p = dict(DEF); p.update(VB); p.update(over)
    pl = [f"* ---- SIM_010 rev 0.5-draft CD_018 variant Vb: {note}"] + [f".param {k}={v}" for k, v in p.items()] + [".param KPB={2*KS} KIB={2e4*KS}"]
    ic33 = "V(VDD_3V3)=%.4f" % (3.3 * float(p["DC0"]))
    s = T.replace("@@PARAMS@@", "\n".join(pl)).replace("@@ANALYSIS@@", ((IC.replace("V(VDD_3V3)=3.3 ", ic33 + " ") + "\n") if ic else "") + analysis)
    s = s.replace("* pdn_template11", f"* {name}{SUF}: variant Vb; {note}\n* pdn_template11", 1)
    assert ".step" not in s
    (H / f"{name}{SUF}.cir").write_text(s); return name + SUF
def nrmeas(t0, t1):
    return "\n".join([f".meas tran NR_MIN MIN V(NRESET) FROM={t0} TO={t1}", ".meas tran TNR_FALL WHEN V(NRESET)=0.65 FALL=1",
        ".meas tran TNR_FALL2 WHEN V(NRESET)=0.65 FALL=2", ".meas tran TNR_RISE WHEN V(NRESET)=1.57 RISE=LAST",
        ".meas tran TNR_RISE1 WHEN V(NRESET)=1.57 RISE=1", f".meas tran TLO_NR INTEG u(1.57-V(NRESET)) FROM={t0} TO={t1}",
        f".meas tran PG_MIN MIN V(PMIC_PGOOD) FROM={t0} TO={t1}", ".meas tran TPG_FALL WHEN V(PMIC_PGOOD)=0.8 FALL=1",
        ".meas tran TPG_RISE WHEN V(PMIC_PGOOD)=0.8 RISE=LAST", f".meas tran TLO_PG INTEG u(0.8-V(PMIC_PGOOD)) FROM={t0} TO={t1}",
        f".meas tran TLO_OK INTEG u(0.5-V(OK)) FROM={t0} TO={t1}", f".meas tran FB2_MIN MIN V(FB_B2_S) FROM=0.45m TO={t1}",
        f".meas tran V33_MIN MIN V(VDD_3V3) FROM={t0} TO={t1}", f".meas tran V18_MIN MIN V(VDD_1V8_RF) FROM={t0} TO={t1}",
        ".meas tran V33_AT_FALL FIND V(VDD_3V3) AT=TNR_FALL", ".meas tran V18_AT_FALL FIND V(VDD_1V8_RF) AT=TNR_FALL",
        ".meas tran V10_AT_FALL FIND V(VDD_1V0_RF) AT=TNR_FALL", ".meas tran V12_AT_FALL FIND V(VDD_1V2) AT=TNR_FALL"])
# ---------- S9-0 / S9-1: burst bench (SIM_008 S8-1 single point) ----------
def burst(tag, sv, kc, ks, J, tdg=4, tend="1.5m", uv=False, g18=0):
    sd, st = K[kc]
    o = dict(TE="100n", VIN_NOM=4.75, VSTART=4.75, KS=ks, TDG=f"{tdg}u", SUPV=sv, SDLY=sd, STH=st, S3G18=g18, SINIT=1); o.update(SUB)
    ms = "200n"
    an = f".tran 0 {tend} 0 {ms} uic\n{NUM}\n* J single point\n.param J={J}\n{bits('J', 7)}\n{SAVE}\n{nrmeas('1u', tend)}"
    n = write(f"{tag}_{supn(sv, g18)}_{kc}_KS{ksn(ks)}_TDG{tdg}_J{J:03d}" + ("_UV29" if uv else ""), o, an,
              f"{tag} burst bench J {J}, KS {ks}, TDG {tdg}u, SUPV {sv} {kc}, VIN 4.75, TE 100n, tran {tend}" + (", UV -29 mV override" if uv else ""))
    if uv:
        p = H / f"{n}.cir"; s = p.read_text(); assert s.count("u(V(FB_B2_S)-({VO2}-0.04))") == 1
        p.write_text(s.replace("u(V(FB_B2_S)-({VO2}-0.04))", "u(V(FB_B2_S)-({VO2}-0.029))").replace("\n* pdn_template11", "\n* SENSITIVITY (test bench, not a circuit change): Buck2 PGOOD UV threshold -29 mV (datasheet worst) in Bok\n* pdn_template11", 1))
    return n
W8 = [4, 68, 20, 0, 6, 84, 36, 64]
# ---------- S9-2 start-up (SIM_008 S8-3 max-C) ----------
def startup(sv, kc, ks, g18=0, tl="95m", tend="110m", vt=3.07):
    sd, st = K[kc]
    o = dict(SS=1, D0="5m", D1="5m", D2="2m", D3=0, TL=tl, VSTART=0, KS=ks, TDG="4u", TVR="200u", VIN_NOM=5.25, SLEWX="4.4k", CS=1, P33="10m", PD="10m",
             P52="25m", SUPV=sv, SDLY=sd, STH=st, S3G18=g18, SINIT=0, VT3N=vt)
    # CD_018: cold start with uic (handoff S9-2); VT3N no longer forced (XU6C inert unless SUPV=3)
    m = [f".tran 0 {tend} 0 2u uic", NUM, SAVE,
         "RQ10 VDD_1V0_RF 0 100", "RQ18 VDD_1V8_RF 0 180", "RQ12 VDD_1V2 0 120", "RQ33 VDD_3V3 0 330",
         ".meas tran T10_IN WHEN V(VDD_1V0_RF)=0.95 RISE=1", ".meas tran T12_IN WHEN V(VDD_1V2)=1.14 RISE=1",
         ".meas tran T18_IN WHEN V(VDD_1V8_RF)=1.71 RISE=1", ".meas tran T33_IN WHEN V(VDD_3V3)=3.135 RISE=1",
         ".meas tran T_ALL_IN PARAM max(max(T10_IN,T12_IN),max(T18_IN,T33_IN))",
         ".meas tran TNR_REL WHEN V(NRESET)=1.57 RISE=1", ".meas tran TNR_MARGIN PARAM TNR_REL-T_ALL_IN",
         ".meas tran TNR_RISE2 WHEN V(NRESET)=1.57 RISE=2", ".meas tran TNR_FALLA WHEN V(NRESET)=1.57 FALL=1",
         ".meas tran TNR_FALL065 WHEN V(NRESET)=0.65 FALL=1",
         ".meas tran NR_MAX_PRE MAX V(NRESET) FROM=0 TO=T_ALL_IN",
         f".meas tran V10_PRE MAX V(VDD_1V0_RF)*(1-u(V(NRESET)-1.57)) FROM=0 TO={tend}",
         f".meas tran NR_MIN_BURST MIN V(NRESET) FROM=95m TO={tend}", ".meas tran NR_AT95 FIND V(NRESET) AT=95m",
         f".meas tran PG_MIN_BURST MIN V(PMIC_PGOOD) FROM=95m TO={tend}", ".meas tran TPG_REL WHEN V(PMIC_PGOOD)=0.8 RISE=1",
         ".meas tran TPG_F2 WHEN V(PMIC_PGOOD)=0.8 FALL=2", ".meas tran TOK_R1 WHEN V(OK)=0.5 RISE=1",
         f".meas tran FB2_MIN_BURST MIN V(FB_B2_S) FROM=95m TO={tend}"]
    for k, n in (("V10", "VDD_1V0_RF"), ("V12", "VDD_1V2"), ("V18", "VDD_1V8_RF"), ("V33", "VDD_3V3")):
        m += [f".meas tran {k}_MAX MAX V({n}) FROM=0 TO={tend}", f".meas tran {k}_ATREL FIND V({n}) WHEN V(NRESET)=1.57 RISE=1",
              f".meas tran {k}_MINPOST MIN V({n})+5*(1-u(V(NRESET)-1.57)) FROM=0 TO={tend}"]
    tln = "" if tl == "95m" else "_TL" + tl
    return write(f"S92_{supn(sv, g18, vt)}_{kc}_KS{ksn(ks)}{tln}", o, "\n".join(m),
                 f"S9-2 start-up max C (SIM_008 S8-3), VIN 0->5.25 in 200u, SLEW 4.4k, SINIT 0, TL {tl}, KS {ks}, SUPV {sv} G18 {g18} VT3N {vt} {kc}, uic, tran {tend}", ic=False)
# ---------- S9-3 / S9-4 / S9-6 fault bench (SCEN 3, CH 0 unless noted) ----------
def fault(tag, sv, kc, faults, tend, ch=0, g18=0, vt=3.07, extra="", ms="5u", lbl=""):
    sd, st = K[kc]
    o = dict(TE="1u", VIN_NOM=5.0, VSTART=5.0, CH=ch, SUPV=sv, SDLY=sd, STH=st, S3G18=g18, VT3N=vt, SINIT=1, TDG="7u"); o.update(faults)
    if "TAG" in o: lbl = lbl + o.pop("TAG")
    an = f".tran 0 {tend} 0 {ms} uic\n{NUM}\n{SAVE}\n{nrmeas('10u', tend)}\n{extra}"
    return write(f"{tag}_{lbl}_{supn(sv, g18, vt)}_{kc}" + ("_CH1" if ch else ""), o, an,
                 f"{tag} {lbl} SUPV {sv} G18 {g18} VT3N {vt} {kc} CH {ch}: " + " ".join(f"{k}={v}" for k, v in faults.items()) + f", tran {tend}")
F3 = {"1V0": dict(FK2=0.90), "1V2": dict(FK1=0.90), "1V8a": dict(FK3=0.85), "1V8b": dict(FK3=0.93), "3V3": dict(FK0=0.85)}
F3T = dict(FT="1m", FRMP="10u", FTR="81m")
VARS = [(0, 0), (1, 0), (2, 0), (3, 0), (3, 1)]
# CD_018 S9-4: (a) FKR0=0.95 = persisting Buck0 fault (S1 holds, correct); (b) DC0=0.98 PGUV0=0.029, recover FKR0=1 (3.234 V); (e) DC0=1.02 no fault
B4 = {"a": dict(FRMP="10m", FT="1m", FK0=0.85, FTR="31m", FKR0=0.95), "b": dict(FRMP="10m", FT="1m", FK0=0.85, FTR="31m", FKR0=1, DC0=0.98, PGUV0=0.029),
      "c": dict(FK0=0.80, FRMP="10u", FT="1m", FTR="1.5m"), "d": dict(FK0=0.93, FRMP="10u", FT="1m", FTR="2m")}
SW6 = "S6sw NRESET 0 sw6c 0 SW6M\n.model SW6M SW(Ron=100 Roff=1T Vt=0.5 Vh=0)\nVsw6 sw6c 0 PWL(0 0 1m 0 1.001m 1 101m 1 101.001m 0)\n.meas tran TREC WHEN V(NRESET)=1.57 RISE=1 TD=101m\n.meas tran NR_AT_100 FIND V(NRESET) AT=100m"
def vt_of(g): return 2.79 if g == 2 else 3.07  # g: 0 G33, 1 G33+G18, 2 G30 (VT3N 2.79, simulation only)
def g_of(g): return 1 if g == 1 else 0
def blocked(f, sv, kc):
    """Cases that hold a TPS3808 SENSE below VIT for > TW: CD_017 TPS3808 BN hard clamp -> LTspice timestep collapse ('trouble with instance xu6c:BN / xu7:BN').
    XU7 (always instantiated, SENSE = VDD_1V8_RF, VIT 1.645/1.67/1.695) trips in 1V8a (1.53 V) at every corner and in 1V8b (1.674 V) at STH 2 (Kimm);
    XU6C (S3, VT3N 3.07) trips in 3V3 (2.805 V). Not run on the CD_017 model; model fix requested."""
    return f == "1V8a" or (f == "1V8b" and K[kc][1] == 2) or (f == "3V3" and sv == 3)
if __name__ == "__main__":
    a = sys.argv[1]; Q = []
    if a == "s0": Q = [burst("S90", 0, "Ktyp", 1, 4), burst("S90", 0, "Ktyp", 10, 4), burst("S90", 0, "Ktyp", 10, 0)]
    elif a == "s1a": Q = [burst("S91a", sv, "Kimm", 1, J) for sv in (1, 2, 3) for J in range(0, 128, 2)]
    elif a == "s1b": Q = [burst("S91b", 1, kc, 1, J, tend="30m") for kc in ("Kimm", "Ktyp") for J in W8]
    elif a == "s1c": Q = [burst("S91c", 1, "Kimm", 1, J, tend="30m", uv=True) for J in W8]
    elif a == "s1d": Q = [burst("S91d", sv, "Kimm", 10, J) for sv in (1, 2, 3) for J in W8]
    elif a == "s1e": Q = [burst("S91e", sv, kc, 1, J) for kc in ("Ktyp", "Kslow") for sv in (1, 2, 3) for J in W8]
    elif a == "s2": Q = [startup(sv, kc, ks, g18) for ks in (1, 10) for sv, g18 in ((1, 0), (2, 0), (3, 0), (3, 1)) for kc in ("Kimm", "Ktyp", "Kslow", "Krel")]
    elif a == "s2tl": Q = [startup(sv, "Ktyp", 1, g18, tl="20m", tend="110m") for sv, g18 in ((1, 0), (2, 0), (3, 0))]
    elif a == "s3": Q = [fault("S93", sv, kc, dict(F3T, **F3[f]), "170m", g18=g, lbl=f) for f in F3 for kc in ("Kslow", "Kimm") for sv, g in VARS]
    elif a in ("s3slow", "s3imm"): Q = [fault("S93", sv, {"s3slow": "Kslow", "s3imm": "Kimm"}[a], dict(F3T, **F3[f]), "170m", g18=g, lbl=f) for f in F3 for sv, g in VARS]
    elif a in ("s4a", "s4b", "s4c", "s4d"): Q = [fault("S94", sv, kc, B4[a[2]], "150m" if a[2] in "ab" else "100m", lbl=a[2]) for sv in (1, 2, 3) for kc in ("Kimm", "Ktyp", "Krel")]
    elif a == "s2ks1": Q = [startup(sv, kc, 1, g18) for sv, g18 in ((1, 0), (2, 0), (3, 0), (3, 1)) for kc in ("Kimm", "Ktyp", "Kslow", "Krel")]
    elif a == "s2ks10": Q = [startup(sv, "Ktyp", 10, g18) for sv, g18 in ((1, 0), (2, 0), (3, 0), (3, 1))]
    elif a in ("s3slowok", "s3immok"):
        kc = "Kslow" if a == "s3slowok" else "Kimm"
        Q = [fault("S93", sv, kc, dict(F3T, **F3[f]), "170m", g18=g, lbl=f) for f in F3 for sv, g in VARS if not blocked(f, sv, kc)]
    elif a == "s4aok": Q = [fault("S94", sv, kc, B4["a"], "150m", lbl="a") for sv in (1, 2) for kc in ("Kimm", "Ktyp", "Krel")]
    elif a == "s4ok": Q = [fault("S94", sv, kc, B4[c], "150m" if c in "ab" else "100m", lbl=c) for c in "bcd" for sv in (1, 2) for kc in ("Kimm", "Ktyp", "Krel")]
    elif a == "s4min": Q = [fault("S94", sv, kc, B4[c], "150m" if c in "ab" else "100m", lbl=c) for c, kcs in (("b", ("Kimm", "Krel")), ("c", ("Ktyp",)), ("d", ("Kimm",))) for sv in (1, 2) for kc in kcs]
    elif a == "s3ch": Q = [fault("S93", sv, "Ktyp", dict(F3T, **F3[f]), "170m", ch=1, g18=g, lbl=f, ms="1u") for f in F3 for sv, g in ((1, 0), (2, 0), (3, 1))]
    elif a == "s4": Q = [fault("S94", sv, kc, B4[c], "150m" if c in "ab" else "100m", lbl=c) for c in "abcd" for sv in (1, 2, 3) for kc in ("Kimm", "Ktyp", "Krel")]
    elif a == "s4g30": Q = [fault("S94", 3, kc, B4[c], "150m" if c in "ab" else "100m", vt=2.79, lbl=c) for c in "abcd" for kc in ("Kimm", "Ktyp", "Krel")]
    elif a == "s6": Q = [fault("S96", sv, "Ktyp", {}, "110m", extra=SW6, lbl="MR") for sv in (0, 1, 2, 3)]
    elif a == "x2": Q = ([startup(sv, kc, ks, g18) for ks in (1, 10) for sv, g18 in ((1, 0), (2, 0), (3, 0), (3, 1)) for kc in ("Kd0", "Ktyp", "Kd2", "Krel")]
                       + [startup(3, kc, 1, 0, vt=2.79) for kc in ("Ktyp", "Krel")])
    elif a == "x2tl": Q = [startup(sv, "Ktyp", 1, g18, tl="20m", tend="110m") for sv, g18 in ((1, 0), (2, 0), (3, 0))]
    elif a in ("x3slow", "x3imm"):
        kc = "Kslow" if a == "x3slow" else "Kimm"
        Q = [fault("S93", sv, kc, dict(F3T, **F3[f]), "170m", g18=g_of(g), vt=vt_of(g), lbl=f) for f in F3 for sv, g in VARS + ([(3, 2)] if f == "3V3" else [])]
    elif a == "x3ch": Q = [fault("S93", sv, "Ktyp", dict(F3T, **F3[f]), "170m", ch=1, g18=g, lbl=f, ms="1u") for f in F3 for sv, g in ((1, 0), (2, 0), (3, 1))]
    elif a in ("x4a", "x4b", "x4c", "x4d"):
        c = a[2]; Q = [fault("S94", sv, kc, B4[c], "150m" if c in "ab" else "100m", vt=vt, lbl=c) for sv, vt in ((1, 3.07), (2, 3.07), (3, 3.07), (3, 2.79)) for kc in ("Kimm", "Ktyp", "Krel")]
        if c == "b": Q.append(fault("S94", 1, "Krel", dict(B4["b"], PGUV0=0.053, TAG="UV53"), "150m", lbl="b"))
    elif a == "x4e": Q = [fault("S94", 1, "Ktyp", dict(DC0=1.02), "30m", lbl="e")]
    elif a == "x6": Q = [fault("S96", sv, "Ktyp", {}, "110m", extra=SW6, lbl="MR") for sv in (0, 1, 2, 3)]
    print(" ".join(Q))
