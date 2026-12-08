#!/usr/bin/env python3
"""SIM_010: derive pdn_template12.cir from circuit_design/pdn.cir rev 0.5-draft CD_017 (copy pdn_rev0.5_cd018_orig.cir, sha256 4a10aaa9...). Same method as mktemplate10 (SIM_008); supervisor subckts untouched, new params go in gen11 DEF.
Parameterisation only (SIM_005 mktemplate07 method). CD_014 differences handled:
 - Buck1 output node VB1_1V2 (C21, C79/R100); RPCB12 {RPCB12V} VB1_1V2 -> VDD_1V2; FB select R47/R48/RS1L/RS1R kept verbatim ({RSNS}, {RS1}, {RS2}).
 - Loop injection VINJ1/VINJ2 now between the buck fb pin (FB1/FB2) and FB_B1_S/FB_B2_S (handoff S6-2); Buck0/3 as SIM_005.
 - NEW copper inductance LCU10 (series with RPCB10) and LCU12 (series with RPCB12), value {LCUX} (1 fH = 'zero', 0.3 nH corner).
 - VARIANT params (RS1, RS2, RPCB10V, RPCB12V, RSNS) are written by gen08.py."""
import re
from pathlib import Path
H = Path(__file__).parent
s = (H / "pdn_rev0.5_cd018_orig.cir").read_text()
out = []
POLY = {"XC33": "{P33}", "XC27": "{P33}", "XC42": "{P33}", "XC43": "{P33}", "XC44": "{P33}", "XC52": "{P52}", "XC28": "{PD}", "XC29": "{PD}", "XC79": "{PD}"}
for ln in s.splitlines():
    t = ln
    if ln.startswith((".param", ".ic", ".tran", ".meas", ".options")) or ln.strip() == ".end":
        if ln.startswith(".param TC"): out.append(".param TC={TCX} TR={TRX}")
        continue
    m = re.match(r"^(XC\w+) (\S+) (\S+) CAPR params: C=(\S+) ESR=(\S+) ESL=(\S+)$", ln)
    if m:
        n, a, b, c, esr, esl = m.groups()
        t = f"{n} {a} {b} CAPR params: C={c} ESR={POLY[n]} ESL={esl}" if n in POLY else f"{n} {a} {b} CAPR params: C={{{c}*CS}} ESR={{{esr}*ESRM}} ESL={esl}"
    t = re.sub(r"^R93 nd28 0 15m$", "R93 nd28 0 {R93X}", t)
    t = re.sub(r"^R94 nd29 0 10m$", "R94 nd29 0 {R94X}", t)
    t = re.sub(r"^R100 nd79 0 10m$", "R100 nd79 0 {R100X}", t)
    t = re.sub(r"^(R9[5-9]) (n\d\d) 0 33m$", r"\1 \2 0 {RDX}", t)
    t = re.sub(r"^RPCB10 n10a VDD_1V0_RF \{RPCB10V\}$", "RPCB10 n10a n10b {RPCB10V}\nLCU10 n10b VDD_1V0_RF {LCUX} Rser=0", t)
    t = re.sub(r"^RPCB12 VB1_1V2 VDD_1V2 \{RPCB12V\}$", "RPCB12 VB1_1V2 n12b {RPCB12V}\nLCU12 n12b VDD_1V2 {LCUX} Rser=0", t)
    t = re.sub(r"^XL5 .*$", "XL5 VB2_1V0 n10a BEAD params: L={40n*L5M} RDC={R5DCR*DCRM} RP=50", t)
    t = re.sub(r"^XL6 .*$", "XL6 VB3_1V8 n18a BEAD params: L={150n*L6M} RDC={3.5m*DCRM} RP=50", t)
    t = re.sub(r"^XFB([34]) (\S+) (\S+) BEAD.*$", r"XFB\1 \2 \3 BEAD params: L={0.5u*FBM} RDC=0.1 RP=220", t)
    t = re.sub(r"^R9([01]) (\S+) 0 0.68$", r"R9\1 \2 0 {R9X}", t)
    t = re.sub(r"^VBAR .*$", "VBAR VIN_BARREL 0 PWL(0 {VSTART} {TVR} {VIN_NOM})", t)
    t = t.replace("{TL+0.2m}", "{TL+TPRE}")
    m = re.match(r"^XB(\d) VIN_5V (\S+) (\S+) 0 BUCK params: VO=(\S+) (.*)$", ln)
    if m:
        i, o, fb, vo, rest = m.groups(); vo = vo.strip("{}"); fbn = f"FB{i}"
        t = f"XB{i} VIN_5V LX{i} {fbn} 0 BUCK params: VO={{{vo}*VSM}} {rest} SLEW={{SLEWX}}\nVAM{i} LX{i} {o} 0\n"
        if i == "0": t += f"VINJ{i} {fbn} {o} 0"
        elif fb == o: t += f"VINJ{i} {fbn} {o} 0 AC {{INJ{i}}}"
        else: t += f"VINJ{i} {fbn} {fb} 0 AC {{INJ{i}}}"
    if t == "Lf a n1 {L}": t = "Lf a n1 {L} Rser=0"
    out.append(t)
txt = "\n".join(out)
for k in ("{TL+TPRE}", "{R93X}", "{R94X}", "{R100X}", "{40n*L5M}", "LCU10 n10b VDD_1V0_RF {LCUX}", "LCU12 n12b VDD_1V2 {LCUX}", "{SLEWX}",
          "XC44 VDD_1V0_RF n44 CAPR params: C=100u ESR={P33}", "XC79 VB1_1V2 nd79 CAPR params: C=100u ESR={PD}",
          "VINJ1 FB1 FB_B1_S 0 AC {INJ1}", "VINJ2 FB2 FB_B2_S 0 AC {INJ2}", "VINJ3 FB3 VB3_1V8 0 AC {INJ3}", "VAM1 LX1 VB1_1V2 0", "VAM2 LX2 VB2_1V0 0",
          "XC68 VDD_1V2 0 CAPR params: C={3.5u*CS}", "XC77 VDD_1V2 0 CAPR params: C={3.5u*CS}", "XC21 VB1_1V2 0 CAPR params: C={19u*CS}",
          "RS1L VB1_1V2 FB_B1_S {RSNS+RS1*1G}", "R48 VDD_1V0_RF FB_B2_S {RSNS+(1-RS2)*1G}", "u(V(FB_B1_S)-1.16)", "Bng 0 NG I=(1-V(OK))*u(1.5-V(NG))/{TDG}-V(OK)*1e6*V(NG)", "Bdb 0 DB I=V(OK)-u(V(NG)-1)*1e6*V(DB)", "FK={FK0} FKR={FKR0}", "VO={3.3*DC0*VSM}", "(3.3*{DC0}-{PGUV0})", "min(1,max(0,(1.5-V(N))*20))", "FK={FK3} FKR={FKR3}", "XU6C VDD_3V3", "Bpgo PMIC_PGOOD", ".func pick3"):
    assert k in txt, k
assert txt.count("{RDX}") == 5 and txt.count("{P33}") == 5 and txt.count("{PD}") == 3
txt += "\n@@PARAMS@@\n@@ANALYSIS@@\n.end\n"
(H / "pdn_template12.cir").write_text("* pdn_template12 (SIM_010, from circuit_design/pdn.cir rev 0.5-draft CD_018 sha256 f2179c572a41...)\n" + txt)
print("ok")
