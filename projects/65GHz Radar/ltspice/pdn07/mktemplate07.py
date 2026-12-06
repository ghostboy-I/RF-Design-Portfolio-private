#!/usr/bin/env python3
"""SIM_005: derive pdn_template07.cir from circuit_design/pdn.cir rev 0.4 CD_008 (copy pdn_rev0.4_cd008_orig.cir).
Parameterisation only, no topology change (same method as SIM_004 mktemplate06.py). CD_008 additions: XC44 in the polymer group (P33),
R99 in the RDX group (5 resistors), XC79 ESR in the PD group (with C28/C29), R100 -> {R100X}, RPCB10 0.5m -> {RPCB10X},
loop injection VINJ1/2/3 (AC only in S13-1)."""
import re
from pathlib import Path
H = Path(__file__).parent
s = (H / "pdn_rev0.4_cd008_orig.cir").read_text()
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
    t = re.sub(r"^RPCB10 n10a VDD_1V0_RF 0.5m$", "RPCB10 n10a VDD_1V0_RF {RPCB10X}", t)
    t = re.sub(r"^XL5 .*$", "XL5 VB2_1V0 n10a BEAD params: L={40n*L5M} RDC={R5DCR*DCRM} RP=50", t)
    t = re.sub(r"^XL6 .*$", "XL6 VB3_1V8 n18a BEAD params: L={150n*L6M} RDC={3.5m*DCRM} RP=50", t)
    t = re.sub(r"^XFB([34]) (\S+) (\S+) BEAD.*$", r"XFB\1 \2 \3 BEAD params: L={0.5u*FBM} RDC=0.1 RP=220", t)
    t = re.sub(r"^R9([01]) (\S+) 0 0.68$", r"R9\1 \2 0 {R9X}", t)
    t = re.sub(r"^VBAR .*$", "VBAR VIN_BARREL 0 PWL(0 {VSTART} {TVR} {VIN_NOM})", t)
    t = t.replace("{TL+0.2m}", "{TL+TPRE}")
    m = re.match(r"^XB(\d) VIN_5V (\S+) (\S+) 0 BUCK params: VO=(\S+) (.*)$", ln)
    if m:
        i, o, fb, vo, rest = m.groups(); vo = vo.strip("{}"); fbn = f"FB{i}"
        t = (f"XB{i} VIN_5V LX{i} {fbn} 0 BUCK params: VO={{{vo}*VSM}} {rest} SLEW={{SLEWX}}\nVAM{i} LX{i} {o} 0\n"
             + (f"VINJ{i} {fbn} {o} 0" if i == "0" else f"VINJ{i} {fbn} {o} 0 AC {{INJ{i}}}"))
    if t == "Lf a n1 {L}": t = "Lf a n1 {L} Rser=0"
    out.append(t)
txt = "\n".join(out)
for k in ("{TL+TPRE}", "{R93X}", "{R94X}", "{R100X}", "{40n*L5M}", "{RPCB10X}", "{SLEWX}", "XC44 VDD_1V0_RF n44 CAPR params: C=100u ESR={P33}",
          "XC79 VDD_1V2 nd79 CAPR params: C=100u ESR={PD}", "VINJ1 FB1 VDD_1V2 0 AC {INJ1}", "XC68 VDD_1V2 0 CAPR params: C={3.5u*CS}", "XC77 VDD_1V2 0 CAPR params: C={3.5u*CS}"):
    assert k in txt, k
assert txt.count("{RDX}") == 5 and txt.count("{P33}") == 5 and txt.count("{PD}") == 3
txt += "\n@@PARAMS@@\n@@ANALYSIS@@\n.end\n"
(H / "pdn_template07.cir").write_text("* pdn_template07 (SIM_005, from circuit_design/pdn.cir rev 0.4 CD_008 sha256 c2382d20...30aa9)\n" + txt)
print("ok")
