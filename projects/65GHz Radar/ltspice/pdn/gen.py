#!/usr/bin/env python3
"""SIM_001 netlist generator (rev 0.3 pre-G3 exploratory). Fills pdn_template.cir with scenario params/analyses.
Usage: python3 gen.py  -> writes all scenario netlists in this folder."""
from pathlib import Path
H = Path(__file__).parent
T = (H / "pdn_template.cir").read_text()
DEF = dict(SW=1, SS=0, FSW="4meg", VIN_NOM=5.0, VSTART=5.0, TVR="1u", D0=0, D1=0, D2=0, D3=0, TL="0.3m",
           CH=1, TE="1u", ST12=1, KS=10, RIB=0.05, ESLB="0.9n", CS=1, ESRM=1, PESR="40m", EN33=1, EN52=1,
           LBM=1, DCRM=1, VSM=1, VO2=1.0)
IC = (".ic V(VDD_3V3)=3.3 V(VDD_1V2)=1.2 V(VB2_1V0)=1.0 V(VDD_1V0_RF)=1.0 V(VB3_1V8)=1.8 V(VDD_1V8_RF)=1.8 "
      "V(VDD_1V8_VCO)=1.8 V(VDD_1V8_CLK)=1.8 V(VIN_5V)=4.5 V(VIN_OR)=4.6 V(VBUS_USB)=5")
def params(over, note):
    p = dict(DEF); p.update(over)
    lines = [f"* ---- SIM_001 scenario parameters: {note}",
             "* KS scales the behavioural loop: KS=10 is the datasheet-calibrated loop (CAL_LOOP: +/-42 mV vs +/-40 mV [V]); KS=1 is the CD_002 loop",
             "* ESLB 0.9n is the ripple-calibrated ESL (CAL_RIPPLE: 4.03 mVpp vs 4 mVpp [V])"]
    for k, v in p.items():
        lines.append(f".param {k}={v}")
    lines.append(".param KPB={2*KS} KIB={2e4*KS}")
    return "\n".join(lines)
def write(name, over, analysis, note):
    s = T.replace("@@PARAMS@@", params(over, note)).replace("@@ANALYSIS@@", analysis)
    s = s.replace("* pdn_template", f"* {name}: {note}\n* pdn_template", 1)
    (H / f"{name}.cir").write_text(s); return name

NUM = ".options cshunt=1e-12 method=gear"
SAVE_R = ".options method=gear\n.save V(VB2_1V0) V(VDD_1V0_RF) V(VB3_1V8) V(VDD_1V8_RF) V(VDD_1V8_VCO) V(VDD_1V8_CLK) V(VDD_1V2) V(VDD_3V3) V(VIN_5V)\n.options plotwinsize=0 numdgt=15 reltol=1e-4"
PINS18 = ["VDD_1V8_RF", "VDD_1V8_VCO", "VDD_1V8_CLK"]
def ripple(name, over, note, fsw=4e6):
    m = []
    for n in ["VB2_1V0", "VDD_1V0_RF", "VB3_1V8"] + PINS18 + ["VDD_1V2", "VDD_3V3", "VIN_5V"]:
        m.append(f".meas tran PP_{n} PP V({n}) FROM=0.35m TO=0.6m")
        m.append(f".meas tran AVG_{n} AVG V({n}) FROM=0.35m TO=0.6m")
    a = f"""{IC}
.tran 0 0.6m 0 1n uic
{SAVE_R}
{chr(10).join(m)}
.four {fsw:g} 9 200 V(VDD_1V0_RF) V(VDD_1V8_RF) V(VDD_1V8_VCO) V(VDD_1V8_CLK) V(VB2_1V0) V(VB3_1V8)"""
    o = dict(CH=0, ST12=0, TL="0.05m"); o.update(over)
    return write(name, o, a, note)

LS_MEAS = """.meas tran V10_MIN MIN V(VDD_1V0_RF) FROM=0.45m TO=1.5m
.meas tran V10_MAX MAX V(VDD_1V0_RF) FROM=0.45m TO=1.5m
.meas tran V10_PRE AVG V(VDD_1V0_RF) FROM=0.45m TO=0.5m
.meas tran V10_CH MIN V(VDD_1V0_RF) FROM=0.5m TO=0.56m
.meas tran V10_CHEND AVG V(VDD_1V0_RF) FROM=0.550m TO=0.557m
.meas tran T10_REC WHEN V(VDD_1V0_RF)=V10_CHEND-5m TD=0.5m RISE=1
.meas tran T10_SETTLE PARAM T10_REC-0.5m
.meas tran V10_DROOP_DYN PARAM V10_CHEND-V10_CH
.meas tran V12_PRE AVG V(VDD_1V2) FROM=0.85m TO=0.9m
.meas tran V12_STEPMIN MIN V(VDD_1V2) FROM=0.9m TO=0.95m
.meas tran V12_END AVG V(VDD_1V2) FROM=1.25m TO=1.3m
.meas tran T12_REC WHEN V(VDD_1V2)=V12_END-5m TD=0.9m RISE=1
.meas tran T12_SETTLE PARAM T12_REC-0.9m
.meas tran VB2_MIN MIN V(VB2_1V0) FROM=0.45m TO=1.5m
.meas tran V18_MIN MIN V(VDD_1V8_RF) FROM=0.45m TO=1.5m
.meas tran V18_MAX MAX V(VDD_1V8_RF) FROM=0.45m TO=1.5m
.meas tran VCO_MIN MIN V(VDD_1V8_VCO) FROM=0.45m TO=1.5m
.meas tran VCO_MAX MAX V(VDD_1V8_VCO) FROM=0.45m TO=1.5m
.meas tran CLK_MIN MIN V(VDD_1V8_CLK) FROM=0.45m TO=1.5m
.meas tran V12_MIN MIN V(VDD_1V2) FROM=0.45m TO=1.5m
.meas tran V12_MAX MAX V(VDD_1V2) FROM=0.45m TO=1.5m
.meas tran V33_MIN MIN V(VDD_3V3) FROM=0.45m TO=1.5m
.meas tran V33_MAX MAX V(VDD_3V3) FROM=0.45m TO=1.5m
.meas tran VIN5_MIN MIN V(VIN_5V) FROM=0.45m TO=1.5m
.meas tran IL2_PK MAX I(VAM2) FROM=0.45m TO=1.5m
.meas tran HDRM33 PARAM VIN5_MIN-V33_MAX"""
PWR = """.meas tran P_USB AVG -V(VBUS_USB)*I(VUSB) FROM=0.5m TO=1.391m
.meas tran P_VIN5 AVG V(VIN_5V)*(I(RF1)) FROM=0.5m TO=1.391m
.meas tran P_BUCKS AVG V(VDD_3V3)*I(VAM0)+V(VDD_1V2)*I(VAM1)+V(VB2_1V0)*I(VAM2)+V(VB3_1V8)*I(VAM3) FROM=0.5m TO=1.391m
.meas tran P_LOAD AVG V(VDD_1V0_RF)*(I(I10s)+I(I10c))+V(VDD_1V8_RF)*(I(I18s)+I(I18c))+V(VDD_1V8_VCO)*I(I18v)+V(VDD_1V8_CLK)*I(I18k)+V(VDD_1V2)*I(I12)+V(VDD_3V3)*I(I33) FROM=0.5m TO=1.391m
.meas tran EFF_PMIC PARAM P_BUCKS/P_VIN5
.meas tran EFF_TOTAL PARAM P_LOAD/P_USB"""
def loadstep(name, over, steps, note, sw=0, extra=""):
    o = dict(SW=sw); o.update(over)
    tr = ".tran 0 1.0m 0 1n uic" if sw else ".tran 0 1.5m 0 20n uic"
    tr += "\n" + (".options method=gear" if sw else NUM)  # no cshunt in switching runs: 1 pF with nH ESLs gives GHz poles
    a = f"""{IC}
{tr}
{steps}
.save V(VBUS_USB) V(VB2_1V0) V(VDD_1V0_RF) V(VB3_1V8) V(VDD_1V8_RF) V(VDD_1V8_VCO) V(VDD_1V8_CLK) V(VDD_1V2) V(VDD_3V3) V(VIN_5V) I(VAM0) I(VAM1) I(VAM2) I(VAM3) I(VUSB) I(RF1) I(I10s) I(I10c) I(I18s) I(I18c) I(I18v) I(I18k) I(I12) I(I33)
.options reltol=1e-4
{LS_MEAS}
{PWR}
{extra}"""
    if sw:  # switching runs end at 1.0 ms (900 s runner timeout): windows clipped, power over 5 chirp periods.
        # reltol 1e-3: reltol 1e-4 failed to converge (0.979 ms, input-capacitor node), also with 10 nF package caps added (60 ns).
        # reltol 1e-3 converges but leaves non-physical single-point spikes at the load edges, so .meas MIN/MAX of switching runs
        # are NOT used for pass/fail; rawfilt.py reports min/max after a 20 ns rolling median (cross-check of the averaged runs only).
        a = a.replace("TO=1.5m", "TO=1.0m").replace("TO=1.391m", "TO=0.9455m").replace(".options reltol=1e-4", ".options reltol=1e-3")
    return write(name, o, a, note)


def acnet():
    s = T.replace("@@PARAMS@@", params(dict(SW=0, CH=0, ST12=0, TL="1u", CS="{table(CORNER,0,1,1,0.8,2,1,3,1,4,1,5,1,6,1,7,1,8,0.8,9,0.8,10,0.8)}", LBM="{table(CORNER,0,1,1,1,2,1.3,3,0.7,4,1,5,1,6,1,7,1,8,1.3,9,0.7,10,0.7)}", ESRM="{table(CORNER,0,1,1,1,2,1,3,1,4,2,5,1,6,1,7,1,8,1,9,2,10,1)}", PESR="{table(CORNER,0,40m,1,40m,2,40m,3,40m,4,40m,5,20m,6,80m,7,40m,8,80m,9,80m,10,40m)}", EN33="{table(CORNER,0,1,1,1,2,1,3,1,4,1,5,1,6,1,7,0,8,1,9,1,10,0)}", EN52="{EN33}"), "S4/S7/S8 AC: bucks replaced by ideal sources + 3 mohm"))
    for i, (out, vo) in enumerate([("VDD_3V3", 3.3), ("VDD_1V2", 1.2), ("VB2_1V0", 1.0), ("VB3_1V8", 1.8)]):
        import re
        s = re.sub(rf"^XB{i} .*$", f"* XB{i} replaced for AC: ideal source (AC 1 V when MODE=0) + RBS (3 mohm; open when MODE=2)\nVAC{i} nb{i} 0 DC {vo} AC {{(1-MODE)*(2-MODE)/2}}\nRB{i} nb{i} LX{i} {{RBS}}", s, flags=re.M)
    an = """.param RBS={if(MODE==2,1e9,3m)}
* MODE 0: H(f) = V(pin)/V(buck source); MODE 1: Z(f) at the pins (1 A AC injected); MODE 2: Z(f) seen at the buck output node (buck open)
IZ10 0 VDD_1V0_RF AC {if(MODE==1,1,0)}
IZ18 0 VDD_1V8_RF AC {if(MODE==1,1,0)}
IZB2 0 VB2_1V0 AC {if(MODE==2,1,0)}
IZB3 0 VB3_1V8 AC {if(MODE==2,1,0)}
.step param MODE list 0 1 2
.step param CORNER 0 10 1
* corners: 0 nom | 1 caps x0.8 | 2 bead L x1.3 | 3 bead L x0.7 | 4 ceramic ESR x2 | 5 polymer ESR 20m | 6 polymer ESR 80m
*          7 C33/C52 removed | 8 caps x0.8 + L x1.3 + ESR 80m | 9 caps x0.8 + L x0.7 + ESR x2 + 80m | 10 C33/C52 removed + caps x0.8 + L x0.7
.ac dec 200 1k 100meg
.save V(VDD_1V0_RF) V(VDD_1V8_RF) V(VDD_1V8_VCO) V(VDD_1V8_CLK) V(VB2_1V0) V(VB3_1V8)
"""
    m = []
    for n in ["VDD_1V0_RF", "VDD_1V8_RF", "VDD_1V8_VCO", "VDD_1V8_CLK", "VB2_1V0", "VB3_1V8"]:
        m.append(f".meas ac PK_{n} MAX mag(V({n}))")
        for f, tag in [(137.5e3, "137k"), (1.1e6, "1M1"), (3.6e6, "3M6"), (4e6, "4M"), (4.4e6, "4M4"), (8e6, "8M"), (100e3, "100k"), (300e3, "300k")]:
            m.append(f".meas ac M{tag}_{n} FIND mag(V({n})) AT {f:g}")
    s = s.replace("@@ANALYSIS@@", an + "\n".join(m))
    s = s.replace("* pdn_template", "* S4_ac_rev0.3: S4 filter transfer/impedance, S7/S8 AC corners\n* pdn_template", 1)
    (H / "S4_ac_rev0.3.cir").write_text(s)

if __name__ == "__main__":
    acnet()
    # S0 .op (averaged, static loads on, no chirp current)
    s0 = [IC, ".tran 0 1.5m 0 20n uic", NUM, ".options reltol=1e-4"]
    for n in ["VIN_OR", "VIN_5V", "VDD_3V3", "VDD_1V2", "VB2_1V0", "VDD_1V0_RF", "VB3_1V8", "VDD_1V8_RF", "VDD_1V8_VCO", "VDD_1V8_CLK"]:
        s0.append(f".meas tran OP_{n} AVG V({n}) FROM=1.3m TO=1.5m")
    s0 += [".meas tran OP_IUSB AVG -I(VUSB) FROM=1.3m TO=1.5m"] + [f".meas tran OP_IVAM{i} AVG I(VAM{i}) FROM=1.3m TO=1.5m" for i in range(4)]
    s0 += [".meas tran OP_DROP_1V0 PARAM OP_VB2_1V0-OP_VDD_1V0_RF", ".meas tran OP_DROP_1V8 PARAM OP_VB3_1V8-OP_VDD_1V8_RF"]
    # static loads at their chirp-ON maximum (1.0 V 2.0 A, 1.8 V 0.75+0.08 A, 1.2 V 1.0 A) to compare with handoff a.3
    s0 += ["* extra DC loads = chirp-ON maxima", "I10x VDD_1V0_RF 0 PWL(0 0 10u 1.4)", "I18x VDD_1V8_RF 0 PWL(0 0 10u 0.45)", "I12x VDD_1V2 0 PWL(0 0 10u 0.7)"]
    write("S0_op_rev0.3", dict(SW=0, CH=0, ST12=0, TL="1u"), "\n".join(s0),
          "S0 DC operating point (settled averaged transient: .op does not converge with the behavioural integrators); loads at max: 1.0 V 2.0 A, 1.8 V 0.75 A (+VCO/CLK 0.08 A), 1.2 V 1.0 A, 3.3 V 0.075 A")
    # S1 startup
    s1m = []
    for n, lo, hi in [("VDD_3V3", 3.135, 3.465), ("VDD_1V2", 1.14, 1.32), ("VDD_1V0_RF", 0.95, 1.05), ("VDD_1V8_RF", 1.71, 1.90),
                      ("VDD_1V8_VCO", 1.71, 1.90), ("VDD_1V8_CLK", 1.71, 1.90)]:
        s1m += [f".meas tran TWIN_{n} WHEN V({n})={lo} RISE=1",
                f".meas tran VMAX_{n} MAX V({n}) FROM=0 TO=20m",
                f".meas tran VATNRST_{n} FIND V({n}) WHEN V(NRESET)=1.57 RISE=1",
                f".meas tran VMIN_POST_{n} MIN V({n}) FROM=19.9m TO=30m",
                f".meas tran VMAX_POST_{n} MAX V({n}) FROM=19.9m TO=30m"]
    s1 = f""".tran 0 30m 0 2u
{NUM}
.step param VIN_NOM list 4.75 5.0 5.25
.save V(VDD_3V3) V(VDD_1V2) V(VB2_1V0) V(VDD_1V0_RF) V(VB3_1V8) V(VDD_1V8_RF) V(VDD_1V8_VCO) V(VDD_1V8_CLK) V(NRESET) V(DB) V(OK) V(VIN_5V) V(VBUS_USB) I(VAM0) I(VAM1) I(VAM2) I(VAM3) I(VUSB)
.options reltol=1e-4
* pre-reset quiescent load of U1 [E] (about 10 mA per rail); also keeps LTspice off an exact zero-current state that stalled the timestep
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
.meas tran NRST_MAX_PRE MAX V(NRESET) FROM=0 TO=15m
.meas tran IL2_PK_SU MAX I(VAM2) FROM=0 TO=15m
.meas tran IL3_PK_SU MAX I(VAM3) FROM=0 TO=15m
.meas tran IL0_PK_SU MAX I(VAM0) FROM=0 TO=15m
.meas tran IUSB_PK_SU MAX -I(VUSB) FROM=0 TO=15m
.meas tran VIN5_MIN_SU MIN V(VIN_5V) FROM=1m TO=15m
{chr(10).join(s1m)}"""
    for ks in (10, 1):
        write(f"S1_startup_KS{ks}_rev0.3", dict(SW=0, SS=1, D0="5m", D1="5m", D2="2m", D3=0, TL="20m", VSTART=0, TVR="200u", KS=ks), s1,
              f"S1 start-up and sequencing, averaged bucks, VIN 4.75/5.0/5.25, loop KS={ks}")
    # S2/S3/S6/S8 ripple (switching)
    ripple("S2_ripple_nom_rev0.3", {}, "S2 steady-state ripple, fsw 4.0 MHz, VIN 5.0 V, static loads, no chirp")
    ripple("S3_ripple_f3m6_rev0.3", dict(FSW="3.6meg"), "S3 ripple, fsw 3.6 MHz", 3.6e6)
    ripple("S3_ripple_f4m4_rev0.3", dict(FSW="4.4meg"), "S3 ripple, fsw 4.4 MHz", 4.4e6)
    ripple("S6_ripple_v525_rev0.3", dict(VIN_NOM=5.25, VSTART=5.25), "S6 ripple, VUSB 5.25 V")
    ripple("S6_ripple_v475_rev0.3", dict(VIN_NOM=4.75, VSTART=4.75), "S6 ripple, VUSB 4.75 V")
    ripple("S8_ripple_noC33_rev0.3", dict(EN33=0, EN52=0), "S8 ripple, C33 and C52 removed (PDN-3 fallback, no extra damping)")
    ripple("S7_ripple_wc_rev0.3", dict(VIN_NOM=5.25, VSTART=5.25, FSW="4.4meg", CS=0.8, LBM=0.7, ESRM=2, PESR="80m"),
           "S7 ripple worst corner: VIN 5.25, fsw 4.4 MHz, caps -20 %, bead L -30 %, ESR x2, polymer ESR 80 mohm", 4.4e6)
    # S5 load steps
    loadstep("S5_load_avg_rev0.3", {}, ".step param TE list 1u 100n\n.step param KS list 1 10 20", "S5 load steps, averaged bucks, edges 1u/100n, loop KS 1/10/20")
    loadstep("S5_load_sw_rev0.3", {}, "", "S5 load steps, SWITCHING bucks, edges 1 us, calibrated loop (also S9 power)", sw=1)
    loadstep("S5_load_sw_te100n_rev0.3", dict(TE="100n"), "", "S5 load steps, SWITCHING bucks, edges 100 ns, calibrated loop", sw=1)
    loadstep("S6_load_vin_rev0.3", dict(TE="100n"), ".step param VIN_NOM list 4.75 5.0 5.25\n.step param KS list 1 10",
             "S6 load steps vs VUSB 4.75/5.0/5.25 V, edges 100 ns, loop KS 1/10")
    # S7 worst-case factorial (64 corners) x loop
    fac = """.step param IDX 0 63 1
.step param KS list 1 10
.param b0={IDX-2*floor(IDX/2)} b1={floor(IDX/2)-2*floor(IDX/4)} b2={floor(IDX/4)-2*floor(IDX/8)}
.param b3={floor(IDX/8)-2*floor(IDX/16)} b4={floor(IDX/16)-2*floor(IDX/32)} b5={floor(IDX/32)-2*floor(IDX/64)}"""
    o7 = dict(TE="100n", VIN_NOM=4.75, VSTART=4.75, VSM="{0.98+0.04*b0}", CS="{0.8+0.2*b1}", LBM="{0.7+0.6*b2}",
              DCRM="{1+0.3*b3}", ESRM="{1+b4}", PESR="{40m+40m*b5}")
    # split into chunks of 32 steps (the runner has a 900 s timeout)
    for vtag, vin in (("", 4.75), ("_v525", 5.25)):
        for ks in (1, 10):
            parts = (("a", "0 31 1"), ("b", "32 63 1")) if ks == 10 else (("a", "0 15 1"), ("b", "16 31 1"), ("c", "32 47 1"), ("d", "48 63 1"))
            for half, rng in parts:
                o = dict(o7); o.update(VIN_NOM=vin, VSTART=vin, KS=ks)
                loadstep(f"S7_load_wc{vtag}_KS{ks}{half}_rev0.3", o, fac.replace(".step param IDX 0 63 1", f".step param IDX {rng}").replace(".step param KS list 1 10\n", ""),
                         f"S7 worst-case factorial (IDX {rng}): VSM 0.98/1.02, caps x0.8/1, bead L x0.7/1.3, DCR x1/1.3, ESR x1/2, polymer ESR 40/80 mohm; VUSB {vin} V; edges 100 ns; loop KS={ks}")
    o7m = dict(TE="1u", VSM="{mc(1,0.02)}", CS="{mc(0.9,0.111)}", LBM="{mc(1,0.3)}", DCRM="{mc(1.15,0.13)}", ESRM="{mc(1.5,0.333)}", PESR="{mc(60m,0.333)}")
    for part, rng in (("a", "1 25 1"), ("b", "26 50 1"), ("c", "51 75 1"), ("d", "76 100 1")):
        loadstep(f"S7_load_mc{part}_rev0.3", o7m, f".step param RUN {rng}", f"S7 Monte Carlo runs {rng} of 100 (uniform): VSM +/-2 %, caps 0.8-1.0, bead L +/-30 %, DCR 1.0-1.3, ESR 1-2x, polymer ESR 40-80 mohm; edges 1 us; KS 10")
    # PDN-2 mitigation check: Buck2 VSET trim at the low worst corner
    o7t = dict(o7); o7t.update(VSM=0.98, CS=0.8, LBM=1.3, DCRM=1.3, ESRM=2, PESR="80m", VO2="{VO2T}")
    loadstep("S7_load_trim_rev0.3", o7t, ".step param VO2T list 1.0 1.005 1.01 1.015\n.step param KS list 1 10\n.param VO2T=1.0",
             "PDN-2 option (a) check: Buck2 VSET 1.000/1.005/1.010/1.015 V at the low worst corner (VSM 0.98 applied to VSET)")
    # S8 damping
    loadstep("S8_load_damp_rev0.3", dict(TE="100n", PESR="{PE}", EN33="{E33}", EN52="{E33}"),
             ".step param PE list 20m 40m 80m\n.step param E33 list 1 0\n.param PE=40m E33=1", "S8 polymer ESR 20/40/80 mohm and C33/C52 removed, edges 100 ns, KS 10")
    print("ok")
