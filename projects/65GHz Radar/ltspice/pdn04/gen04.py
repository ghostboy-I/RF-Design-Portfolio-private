#!/usr/bin/env python3
"""SIM_002 netlist generator, rev 0.4 (CD_004 pdn.cir, C27 fitted). Usage: python3 gen04.py -> writes scenario netlists."""
import re
from pathlib import Path
H = Path(__file__).parent
T = (H / "pdn_template04.cir").read_text()
DEF = dict(V40=0, L5N="{if(V40,40n,33n)}", SW=0, SS=0, FSW="4meg", VIN_NOM=5.0, VSTART=5.0, TVR="1u", D0=0, D1=0, D2=0, D3=0, TL="0.3m", CH=1, TE="1u",
           KS=10, RIB=0.05, ESLB="0.9n", VO2=1.000, VO3=1.800, CS=1, ESRM=1, P33="15m", P52="30m", L5M=1, L6M=1, FBM=1,
           DCRM=1, R5DCR="1m", VSM=1, R9X=0.68, INJ2=0, INJ3=0)
IC = (".ic V(VDD_3V3)=3.3 V(VDD_1V2)=1.2 V(VB2_1V0)=1.0 V(VDD_1V0_RF)=1.0 V(VB3_1V8)=1.8 V(VDD_1V8_RF)=1.8 "
      "V(VDD_1V8_VCO)=1.8 V(VDD_1V8_CLK)=1.8 V(VIN_5V)=4.6 V(VIN_OR)=4.65 V(VIN_BARREL)=5")
NUM = ".options cshunt=1e-12 method=gear reltol=1e-4"
def write(name, over, analysis, note, c27=True, fbn2="VB2_1V0", ic=True):
    p = dict(DEF); p.update(over)
    pl = [f"* ---- SIM_002 rev 0.4 scenario: {note}"] + [f".param {k}={v}" for k, v in p.items()] + [".param KPB={2*KS} KIB={2e4*KS}"]
    s = T.replace("@@PARAMS@@", "\n".join(pl)).replace("@@ANALYSIS@@", ((IC + "\n") if ic else "") + analysis)
    s = s.replace("@@C27@@", "" if c27 else "* C27 removed for this scenario (DNP comparison): ").replace("{FBN2}", fbn2)
    s = s.replace("* pdn_template04", f"* {name}: {note}\n* pdn_template04", 1)
    (H / f"{name}.cir").write_text(s); return name

ALLV = ["VIN_BARREL", "VIN_OR", "VIN_5V", "VDD_3V3", "VDD_1V2", "VB2_1V0", "VDD_1V0_RF", "VB3_1V8", "VDD_1V8_RF", "VDD_1V8_VCO", "VDD_1V8_CLK"]
LS = """.meas tran V10_MIN MIN V(VDD_1V0_RF) FROM=0.45m TO={TEND}
.meas tran V10_MAX MAX V(VDD_1V0_RF) FROM=0.45m TO={TEND}
.meas tran VB2_MIN MIN V(VB2_1V0) FROM=0.45m TO={TEND}
.meas tran VB2_MAX MAX V(VB2_1V0) FROM=0.45m TO={TEND}
.meas tran V18_MIN MIN V(VDD_1V8_RF) FROM=0.45m TO={TEND}
.meas tran V18_MAX MAX V(VDD_1V8_RF) FROM=0.45m TO={TEND}
.meas tran VCO_MIN MIN V(VDD_1V8_VCO) FROM=0.45m TO={TEND}
.meas tran VCO_MAX MAX V(VDD_1V8_VCO) FROM=0.45m TO={TEND}
.meas tran CLK_MIN MIN V(VDD_1V8_CLK) FROM=0.45m TO={TEND}
.meas tran CLK_MAX MAX V(VDD_1V8_CLK) FROM=0.45m TO={TEND}
.meas tran V12_MIN MIN V(VDD_1V2) FROM=0.45m TO={TEND}
.meas tran V12_MAX MAX V(VDD_1V2) FROM=0.45m TO={TEND}
.meas tran V33_MIN MIN V(VDD_3V3) FROM=0.45m TO={TEND}
.meas tran V33_MAX MAX V(VDD_3V3) FROM=0.45m TO={TEND}
.meas tran VIN5_MIN MIN V(VIN_5V) FROM=0.45m TO={TEND}
.meas tran IL2_PK MAX I(VAM2) FROM=0.45m TO={TEND}
.meas tran IL3_PK MAX I(VAM3) FROM=0.45m TO={TEND}
.meas tran V10_PRE AVG V(VDD_1V0_RF) FROM=0.45m TO=0.5m"""
PWR = """.meas tran IIN_AVG AVG -I(VBAR) FROM=0.5m TO=0.9455m
.meas tran IIN_MAX MAX -I(VBAR) FROM=0.45m TO={TEND}
.meas tran P_IN AVG -V(VIN_BARREL)*I(VBAR) FROM=0.5m TO=0.9455m
.meas tran P_VIN5 AVG V(VIN_5V)*I(RF1) FROM=0.5m TO=0.9455m
.meas tran P_BUCKS AVG V(VDD_3V3)*I(VAM0)+V(VDD_1V2)*I(VAM1)+V(VB2_1V0)*I(VAM2)+V(VB3_1V8)*I(VAM3) FROM=0.5m TO=0.9455m
.meas tran P_LOAD AVG V(VDD_1V0_RF)*(I(I10s)+I(I10c))+V(VDD_1V8_RF)*(I(I18s)+I(I18c))+V(VDD_1V8_VCO)*I(I18v)+V(VDD_1V8_CLK)*I(I18k)+V(VDD_1V2)*I(I12)+V(VDD_3V3)*I(I33) FROM=0.5m TO=0.9455m
.meas tran EFF_PMIC PARAM P_BUCKS/P_VIN5
.meas tran EFF_TOTAL PARAM P_LOAD/P_IN"""
def loadstep(name, over, steps, note, sw=0, tend="1.5m", c27=True, fbn2="VB2_1V0", extra=""):
    o = dict(SW=sw); o.update(over)
    tr = f".tran 0 {tend} 0 {'1n' if sw else ('200n' if 'IDX' in steps or 'RUN' in steps else '20n')} uic\n" + (".options method=gear reltol=1e-3" if sw else NUM)
    sv = ".save " + " ".join(f"V({n})" for n in ALLV) + " I(VAM0) I(VAM1) I(VAM2) I(VAM3) I(VBAR) I(RF1) I(I10s) I(I10c) I(I18s) I(I18c) I(I18v) I(I18k) I(I12) I(I33)"
    a = f"{tr}\n{steps}\n{sv}\n{LS.replace('{TEND}', tend)}\n{PWR.replace('{TEND}', tend)}\n{extra}"
    return write(name, o, a, note, c27=c27, fbn2=fbn2)

def ripple(name, over, note, fsw=4e6):
    m = []
    for n in ["VB2_1V0", "VDD_1V0_RF", "VB3_1V8", "VDD_1V8_RF", "VDD_1V8_VCO", "VDD_1V8_CLK", "VDD_1V2", "VDD_3V3", "VIN_5V"]:
        m += [f".meas tran PP_{n} PP V({n}) FROM=0.35m TO=0.6m", f".meas tran AVG_{n} AVG V({n}) FROM=0.35m TO=0.6m"]
    a = (".tran 0 0.6m 0 1n uic\n.options method=gear plotwinsize=0 numdgt=15 reltol=1e-4\n"
         ".save V(VB2_1V0) V(VDD_1V0_RF) V(VB3_1V8) V(VDD_1V8_RF) V(VDD_1V8_VCO) V(VDD_1V8_CLK) V(VDD_1V2) V(VDD_3V3) V(VIN_5V)\n"
         + "\n".join(m) + f"\n.four {fsw:g} 5 200 V(VDD_1V0_RF) V(VDD_1V8_RF) V(VDD_1V8_VCO) V(VDD_1V8_CLK)")
    o = dict(SW=1, CH=0, TL="0.05m"); o.update(over)
    return write(name, o, a, note)

# 8-factor factorial: b0 VSM .98/1.02, b1 CS .8/1, b2 L5M=L6M lo/hi, b3 FBM .7/1.3, b4 DCRM 1/1.3, b5 ESRM 1/2,
# b6 polymer ESR lo/hi (C33/C27 10/25m, C52 25/40m), b7 R5DCR 0.7/1.0m
BITS = "\n".join([".param b%d={floor(IDX/%d)-2*floor(IDX/%d)}" % (k, 2**k, 2**(k+1)) for k in range(8)])
def fac(llo, lhi):
    return dict(VSM="{0.98+0.04*b0}", CS="{0.8+0.2*b1}", L5M=f"{{{llo}+{lhi-llo:g}*b2}}", L6M="{L5M}", FBM="{0.7+0.6*b3}",
                DCRM="{1+0.3*b4}", ESRM="{1+b5}", P33="{10m+15m*b6}", P52="{25m+15m*b6}", R5DCR="{if(V40,0.78m,0.7m+0.3m*b7)}")

if __name__ == "__main__":
    # S0
    s0 = [".tran 0 1.5m 0 20n uic", NUM, ".step param XLD list 0 1",
          "* XLD=1 adds DC loads up to chirp-ON maxima: 1.0 V 2.0 A, 1.8 V RF 0.75 A, 1.2 V 1.0 A",
          "I10x VDD_1V0_RF 0 PWL(0 0 10u {1.4*XLD})", "I18x VDD_1V8_RF 0 PWL(0 0 10u {0.45*XLD})", "I12x VDD_1V2 0 PWL(0 0 10u {0.7*XLD})"]
    s0 += [f".meas tran OP_{n} AVG V({n}) FROM=1.3m TO=1.5m" for n in ALLV]
    s0 += [".meas tran OP_IIN AVG -I(VBAR) FROM=1.3m TO=1.5m"] + [f".meas tran OP_IL{i} AVG I(VAM{i}) FROM=1.3m TO=1.5m" for i in range(4)]
    s0 += [".meas tran OP_DROP10 PARAM OP_VB2_1V0-OP_VDD_1V0_RF", ".meas tran OP_DROP18 PARAM OP_VB3_1V8-OP_VDD_1V8_RF"]
    write("S0_op_rev0.4", dict(CH=0, TL="1u", **{}) | {"TL": "1u"}, "\n".join(s0).replace("PWL(0 0 {TL}", "PWL(0 0 {TL}"),
          "S0 operating point (settled averaged transient), static loads; XLD=1 at chirp-ON maxima")
    # S1 start-up (also S13-4 inrush)
    s1m = []
    for n, lo, hi in [("VDD_3V3", 3.135, 3.465), ("VDD_1V2", 1.14, 1.32), ("VDD_1V0_RF", 0.95, 1.05), ("VDD_1V8_RF", 1.71, 1.90),
                      ("VDD_1V8_VCO", 1.71, 1.90), ("VDD_1V8_CLK", 1.71, 1.90)]:
        s1m += [f".meas tran TWIN_{n} WHEN V({n})={lo} RISE=1", f".meas tran VMAX_{n} MAX V({n}) FROM=0 TO=30m",
                f".meas tran VATNRST_{n} FIND V({n}) WHEN V(NRESET)=1.57 RISE=1",
                f".meas tran VMIN_POST_{n} MIN V({n}) FROM=21m TO=30m"]
    s1 = f""".tran 0 30m 0 2u
{NUM}
.step param VIN_NOM list 4.75 5.0 5.25
.save V(VDD_3V3) V(VDD_1V2) V(VB2_1V0) V(VDD_1V0_RF) V(VB3_1V8) V(VDD_1V8_RF) V(VDD_1V8_VCO) V(VDD_1V8_CLK) V(NRESET) V(DB) V(OK) V(VIN_5V) I(VAM0) I(VAM1) I(VAM2) I(VAM3) I(VBAR)
* pre-reset quiescent load of U1 [E] (about 10 mA per rail), as SIM_001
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
        write(f"S1_startup_KS{ks}_rev0.4", dict(SS=1, D0="5m", D1="5m", D2="2m", D3=0, TL="20m", VSTART=0, TVR="200u", KS=ks), s1,
              f"S1 start-up, averaged, VIN 4.75/5.0/5.25 (0 -> VIN in 200 us), KS={ks}", ic=False)
    # ripple
    ripple("S2_ripple_nom_rev0.4", {}, "S2 ripple fsw 4.0 MHz VIN 5.0 nominal")
    ripple("S3_ripple_f3m6_rev0.4", dict(FSW="3.6meg"), "S3 ripple fsw 3.6 MHz", 3.6e6)
    ripple("S3_ripple_f4m4_rev0.4", dict(FSW="4.4meg"), "S3 ripple fsw 4.4 MHz", 4.4e6)
    ripple("S6_ripple_v475_rev0.4", dict(VIN_NOM=4.75, VSTART=4.75), "S6 ripple VIN 4.75")
    ripple("S6_ripple_v525_rev0.4", dict(VIN_NOM=5.25, VSTART=5.25), "S6 ripple VIN 5.25")
    # S5 averaged
    loadstep("S5_load_avg_rev0.4", {}, ".step param TE list 1u 100n\n.step param KS list 1 10", "S5 chirp load steps, averaged, TE 1u/100n, KS 1/10")
    loadstep("S5_load_sw_rev0.4", {}, "", "S5 chirp load steps SWITCHING, TE 1 us, KS 10 (also S9, S12)", sw=1, tend="1.0m")
    loadstep("S5_load_sw_te100n_rev0.4", dict(TE="100n"), "", "S5 chirp load steps SWITCHING, TE 100 ns, KS 10", sw=1, tend="1.0m")
    loadstep("S5v_L40_load_avg_rev0.4", dict(V40=1), ".step param TE list 1u 100n\n.step param KS list 1 10", "S5 variant L5 = XGL4020-400MEC 40 nH / 0.78 mohm, averaged")
    ripple("S2v_L40_ripple_nom_rev0.4", dict(V40=1), "S2 variant L5 40 nH, fsw 4.0 MHz")
    ripple("S3v_L40_ripple_f3m6_rev0.4", dict(V40=1, FSW="3.6meg"), "S3 variant L5 40 nH, fsw 3.6 MHz", 3.6e6)
    ripple("S3v_L40_ripple_f4m4_rev0.4", dict(V40=1, FSW="4.4meg"), "S3 variant L5 40 nH, fsw 4.4 MHz", 4.4e6)
    loadstep("S6_load_vin_rev0.4", dict(TE="100n"), ".step param VIN_NOM list 4.75 5.0 5.25\n.step param KS list 1 10", "S6 load steps vs VIN, TE 100n, KS 1/10")
    # S7 factorial (averaged, 1.0 ms, TE 100 ns, VIN 4.75)
    for tag, llo, lhi, ks, v40 in (("L20_KS10", 0.8, 1.2, 10, 0), ("L30_KS10", 0.7, 1.3, 10, 0), ("L20_KS1", 0.8, 1.2, 1, 0), ("L40v_L20_KS10", 0.8, 1.2, 10, 1), ("L40v_L20_KS1", 0.8, 1.2, 1, 1)):
        for part, rng in (("a", "0 127 1"), ("b", "128 255 1")):
            o = dict(TE="100n", VIN_NOM=4.75, VSTART=4.75, KS=ks, V40=v40); o.update(fac(llo, lhi))
            loadstep(f"S7_wc_{tag}{part}_rev0.4", o, f".step param IDX {rng}\n{BITS}",
                     f"S7 256-corner factorial IDX {rng}, L5/L6 x{llo}/{lhi}, KS={ks}, VIN 4.75, TE 100n", tend="1.0m")
    o = dict(TE="1u", VSM="{mc(1,0.02)}", CS="{mc(0.9,0.111)}", L5M="{mc(1,0.2)}", L6M="{mc(1,0.2)}", FBM="{mc(1,0.3)}", DCRM="{mc(1.15,0.13)}",
             ESRM="{mc(1.5,0.333)}", P33="{mc(17.5m,0.4286)}", P52="{mc(32.5m,0.2308)}", R5DCR="{mc(0.85m,0.1765)}")
    loadstep("S7_mc_rev0.4", o, ".step param RUN 1 100 1", "S7 Monte Carlo 100 runs (uniform), KS 10, TE 1u, VIN 5.0", tend="1.0m")
    # S10 C27 DNP comparison (nominal + factorial KS10 L20)
    loadstep("S10_noC27_nom_rev0.4", dict(TE="100n"), ".step param KS list 1 10", "S10 comparison: C27 NOT fitted, nominal, TE 100n", c27=False)
    for part, rng in (("a", "0 127 1"), ("b", "128 255 1")):
        o = dict(TE="100n", VIN_NOM=4.75, VSTART=4.75); o.update(fac(0.8, 1.2))
        loadstep(f"S10_noC27_wc{part}_rev0.4", o, f".step param IDX {rng}\n{BITS}", "S10 comparison factorial, C27 NOT fitted", tend="1.0m", c27=False)
    # S8 damping (averaged load)
    loadstep("S8_damp_P33_rev0.4", dict(TE="100n"), ".step param P33 list 5m 10m 15m 25m 40m", "S8 C33/C27 ESR sweep", tend="1.0m")
    loadstep("S8_damp_P52_rev0.4", dict(TE="100n"), ".step param P52 list 15m 25m 40m 60m\n.step param R9X list 0.47 0.68 1.0", "S8 C52 ESR and R90/R91 sweep", tend="1.0m")
    # S11 remote sense (Buck2 FB at VDD_1V0_RF)
    loadstep("S11_rsense_rev0.4", dict(TE="100n"), ".step param KS list 1 10", "S11 remote sense informative", fbn2="VDD_1V0_RF")
    # S13-3 step 0.1 -> 2.0 A at VDD_1V0_RF, 100 ns, no chirp
    st = """.step param KS list 1 10
.step param IDX list 0 255
* I10s supplies 0.6 A static; I13 makes the total 0.1 -> 2.0 -> 0.1 A
I13 VDD_1V0_RF 0 PWL(0 0 0.3m 0 {0.3m+1u} -0.5 0.6m -0.5 {0.6m+100n} 1.4 0.9m 1.4 {0.9m+100n} -0.5)
.meas tran S13_VPRE AVG V(VDD_1V0_RF) FROM=0.55m TO=0.6m
.meas tran S13_VMIN MIN V(VDD_1V0_RF) FROM=0.6m TO=0.9m
.meas tran S13_VHI AVG V(VDD_1V0_RF) FROM=0.85m TO=0.9m
.meas tran S13_VMAXU MAX V(VDD_1V0_RF) FROM=0.6m TO=0.9m
.meas tran S13_VMAX MAX V(VDD_1V0_RF) FROM=0.9m TO=1.2m
.meas tran S13_VLO AVG V(VDD_1V0_RF) FROM=1.15m TO=1.2m
.meas tran S13_VMINU MIN V(VDD_1V0_RF) FROM=0.9m TO=1.2m"""
    # IDX list 0 255 => corner 0 (nominal) and 255 (all high); and a 4-corner subset
    st = st.replace(".step param IDX list 0 255", ".step param IDX list 0 2 130 255")
    o = dict(CH=0, TL="1u", TE="100n"); o.update(fac(0.8, 1.2))
    s = loadstep("S13_step_rev0.4", o, st + "\n" + BITS, "S13-3 0.1 -> 2.0 A step 100 ns at VDD_1V0_RF; corners IDX 0/2/130/255", tend="1.2m")
    print("ok")
