#!/usr/bin/env python3
"""SIM_002 AC netlists: S4 (filter H/Z, factorial, ideal source + 3 mohm) and S13 (loop gain, Middlebrook voltage injection
in the FB path of the behavioural XB2/XB3, SW=0 averaged, linearised at .op). V40=1 selects the L5 variant (XGL4020-400MEC 40 nH, DCR 0.78 mohm max)."""
import re
from gen04 import write, BITS, fac, T
from pathlib import Path
H = Path(__file__).parent
FAC = fac(0.8, 1.2); FAC["R5DCR"] = "{if(V40,0.78m,0.7m+0.3m*b7)}"
LIN = """* S13 linear small-signal equivalent of BUCK in averaged mode (SW=0, SS=0, enabled, duty not clamped):
* V(swn) = V(vin)*duty = ref + int + KP*(ref-fb) - RI*I(Vsen) exactly (vin cancels), so the loop small-signal is identical.
* Used because .op does not converge with the min/max/u() behavioural sources. Input-current (Bin) not included (VIN fixed).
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
FACP = ".param L5N={if(V40,40n,33n)}\n" + BITS
def ac_s4(name, v40list, note, c27=True):
    o = dict(CH=0, TL="1", L5N="{if(V40,40n,33n)}"); o.update(FAC)
    an = f""".param RBS={{if(MODE==2,1e9,3m)}}
IZ10 0 VDD_1V0_RF AC {{if(MODE==1,1,0)}}
IZ18 0 VDD_1V8_RF AC {{if(MODE==1,1,0)}}
.step param V40 list {v40list}
.step param MODE list 0 1
.step param IDX 0 255 1
{BITS}
.ac dec 100 1k 30meg
.save V(VDD_1V0_RF) V(VDD_1V8_RF) V(VDD_1V8_VCO) V(VDD_1V8_CLK)"""
    write(name, o, an, note, c27=c27, ic=False)
    s = (H / f"{name}.cir").read_text()
    for i, (out, vo) in enumerate([("VDD_3V3", 3.3), ("VDD_1V2", 1.2), ("VB2_1V0", 1.0), ("VB3_1V8", 1.8)]):
        s = re.sub(rf"^XB{i} .*$", f"* XB{i} replaced for AC (S4): ideal source + RBS 3 mohm\nVAC{i} nb{i} 0 DC {vo} AC {{1-MODE}}\nRB{i} nb{i} LX{i} {{RBS}}", s, flags=re.M)
    s = re.sub(r"^\.param V40=.*$", "", s, flags=re.M)
    (H / f"{name}.cir").write_text(s)
def ac_s13(name, v40, ks, fb="VB2_1V0", c27=True, note=""):
    o = dict(CH=0, TL="1", SW=0, SS=0, KS=ks, INJ2=1, INJ3=1, L5N="{if(V40,40n,33n)}"); o.update(FAC)
    an = f""".param V40={v40}
* DC loads for the linearisation point (transient PWLs are 0 at .op): Buck2 0.6/2.0 A, Buck3 0.30/0.75 A (+VCO/CLK 0.08 A)
IDC10 VDD_1V0_RF 0 {{if(LD,2.0,0.6)}}
IDC18 VDD_1V8_RF 0 {{if(LD,0.67,0.22)}}
IDC18v VDD_1V8_VCO 0 0.05
IDC18k VDD_1V8_CLK 0 0.03
IDC12 VDD_1V2 0 0.3
IDC33 VDD_3V3 0 0.075
.step param LD list 0 1
.step param IDX 0 255 1
{BITS}
.ac dec 100 100 30meg
.save V(VB2_1V0) V(FB2) V(VB3_1V8) V(FB3) V(VDD_1V0_RF)"""
    write(name, o, an, note, c27=c27, fbn2=fb, ic=False)
    s = (H / f"{name}.cir").read_text()
    s = s.replace(".subckt CAPR", LIN + "\n.subckt CAPR", 1)
    s = re.sub(r"^(XB[0-3] VIN_5V \S+ \S+ 0) BUCK params: VO=(\S+) .*$", r"\1 BUCKLIN params: VO=\2 KP={KPB} KI={KIB} RI={RIB}", s, flags=re.M)
    s = re.sub(r"^\.param V40=.*$\n(?!\* DC)", "", s, count=1, flags=re.M)
    (H / f"{name}.cir").write_text(s)
def zout(name, v40, ks):
    o = dict(CH=0, TL="1", KS=ks, INJ2=0, INJ3=0); o.update(FAC)
    an = f""".param V40={v40}
IDC10 VDD_1V0_RF 0 0.6
IDC18 VDD_1V8_RF 0 0.22
IDC18v VDD_1V8_VCO 0 0.05
IDC18k VDD_1V8_CLK 0 0.03
IDC12 VDD_1V2 0 0.3
IDC33 VDD_3V3 0 0.075
IZA 0 VB2_1V0 AC {{1-P}}
IZB 0 VDD_1V0_RF AC {{P}}
IZC 0 VDD_1V8_RF AC {{P}}
.step param P list 0 1
.step param IDX 0 255 1
{BITS}
.ac dec 100 1k 10meg
.save V(VB2_1V0) V(VDD_1V0_RF) V(VDD_1V8_RF)"""
    write(name, o, an, f"S13-2 closed-loop Zout, KS={ks}, V40={v40} (P=0: 1 A at VB2_1V0; P=1: 1 A at VDD_1V0_RF and VDD_1V8_RF)", ic=False)
    s = (H / f"{name}.cir").read_text()
    s = s.replace(".subckt CAPR", LIN + "\n.subckt CAPR", 1)
    s = re.sub(r"^(XB[0-3] VIN_5V \S+ \S+ 0) BUCK params: VO=(\S+) .*$", r"\1 BUCKLIN params: VO=\2 KP={KPB} KI={KIB} RI={RIB}", s, flags=re.M)
    s = re.sub(r"^\.param V40=0$\n", "", s, count=1, flags=re.M)
    (H / f"{name}.cir").write_text(s)
def _old(name, v40, ks):
    o = dict(CH=0, TL="1", KS=ks, L5N="{if(V40,40n,33n)}"); o.update(FAC)
    an = f""".param V40={v40}
IDC10 VDD_1V0_RF 0 0.6
IDC18 VDD_1V8_RF 0 0.22
IZ 0 {{if(P,'VDD_1V0_RF','VB2_1V0')}} AC 1
.step param IDX list 0 255
{BITS}
.ac dec 100 1k 10meg
.save V(VB2_1V0) V(VDD_1V0_RF)"""
    return an
if __name__ == "__main__":
    ac_s4("S4_ac_fac_rev0.4", "0 1", "S4 AC filter H(f) (MODE 0) and pin Z (MODE 1), 256-corner factorial, V40=0 baseline 33n, V40=1 L5 40n variant")
    for ks in (10, 1):
        for v in (0, 1):
            ac_s13(f"S13_lg_KS{ks}_L{'40' if v else '33'}_rev0.4", v, ks, note=f"S13 loop gain Buck2/Buck3, KS={ks}, L5 {'40n var' if v else '33n base'}, 256 corners x 2 loads")
    for ks in (10, 1):
        for v in (0, 1): zout(f"S13_zout_KS{ks}_L{'40' if v else '33'}_rev0.4", v, ks)
    ac_s13("S11_lg_rsense_rev0.4", 0, 10, fb="VDD_1V0_RF", note="S11 loop gain with remote sense (informative)")
    print("ok")
