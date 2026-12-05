#!/usr/bin/env python3
"""SIM_003: derive pdn_template05.cir from circuit_design/pdn.cir rev 0.4 CD_005 (copy: pdn_rev0.4_cd005_orig.cir,
sha256 6185f983...55a6). Parameterisation only, no topology change (the S10 fallback edit is applied per scenario in gen05.py).
Added vs the netlist: tolerance params, zero-volt ammeters VAM0-3, FB-path injection sources VINJ2/VINJ3 (0 V DC, AC only in S13),
chirp start delay TPRE (default 0.2 ms = netlist value), damper params PD (C28/C29 ESR), R93X/R94X."""
import re
from pathlib import Path
H = Path(__file__).parent
s = (H / "pdn_rev0.4_cd005_orig.cir").read_text()
out = []
POLY = {"XC33": "{P33}", "XC27": "{P33}", "XC52": "{P52}", "XC28": "{PD}", "XC29": "{PD}"}
for ln in s.splitlines():
    t = ln
    if ln.startswith((".param", ".ic", ".tran", ".meas", ".options")) or ln.strip() == ".end":
        if ln.startswith(".param TC"): out.append(".param TC={TCX} TR={TRX}")
        continue
    m = re.match(r"^(XC\w+) (\S+) (\S+) CAPR params: C=(\S+) ESR=(\S+) ESL=(\S+)$", ln)
    if m:
        n, a, b, c, esr, esl = m.groups()
        if n in POLY:
            t = f"{n} {a} {b} CAPR params: C={c} ESR={POLY[n]} ESL={esl}"
            if n == "XC27": t = f"@@C27@@{t}"
            if n == "XC28": t = f"@@C28@@{t}"
        else:
            t = f"{n} {a} {b} CAPR params: C={{{c}*CS}} ESR={{{esr}*ESRM}} ESL={esl}"
    t = re.sub(r"^R93 nd28 0 15m$", "@@C28@@R93 nd28 0 {R93X}", t)
    t = re.sub(r"^R94 nd29 0 15m$", "R94 nd29 0 {R94X}", t)
    t = re.sub(r"^XL5 .*$", "XL5 VB2_1V0 n10a BEAD params: L={40n*L5M} RDC={R5DCR*DCRM} RP=50", t)
    t = re.sub(r"^XL6 .*$", "XL6 VB3_1V8 n18a BEAD params: L={150n*L6M} RDC={3.5m*DCRM} RP=50", t)
    t = re.sub(r"^XFB([34]) (\S+) (\S+) BEAD.*$", r"XFB\1 \2 \3 BEAD params: L={0.5u*FBM} RDC=0.1 RP=220", t)
    t = re.sub(r"^R9([01]) (\S+) 0 0.68$", r"R9\1 \2 0 {R9X}", t)
    t = re.sub(r"^VBAR .*$", "VBAR VIN_BARREL 0 PWL(0 {VSTART} {TVR} {VIN_NOM})", t)
    t = t.replace("{TL+0.2m}", "{TL+TPRE}")
    m = re.match(r"^XB(\d) VIN_5V (\S+) (\S+) 0 BUCK params: VO=(\S+) (.*)$", ln)
    if m:
        i, o, fb, vo, rest = m.groups(); vo = vo.strip("{}"); fbn = f"FB{i}"
        t = (f"XB{i} VIN_5V LX{i} {fbn} 0 BUCK params: VO={{{vo}*VSM}} {rest}\nVAM{i} LX{i} {o} 0\n"
             + (f"VINJ{i} {fbn} {o} 0" if i in "01" else f"VINJ{i} {fbn} @@FBSRC{i}@@ 0 AC {{INJ{i}}}"))
    if t == "Lf a n1 {L}": t = "* SIM_003: Rser=0 so that LTspice adds no default 1 mohm inductor resistance (DCR is explicit in Rdc)\nLf a n1 {L} Rser=0"
    out.append(t)
txt = "\n".join(out).replace("@@FBSRC2@@", "{FBN2}").replace("@@FBSRC3@@", "VB3_1V8")
assert "{TL+TPRE}" in txt and "@@C28@@XC28" in txt and "@@C28@@R93" in txt and "{R94X}" in txt and "{40n*L5M}" in txt
txt += "\n@@PARAMS@@\n@@ANALYSIS@@\n.end\n"
(H / "pdn_template05.cir").write_text("* pdn_template05 (SIM_003, from circuit_design/pdn.cir rev 0.4 CD_005)\n" + txt)
print("ok")
