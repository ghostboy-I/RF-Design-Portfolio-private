#!/usr/bin/env python3
"""SIM_010 S9-5 HARNESS (block level, not netlist evidence): S1 U6 (XU6A + XU6B1, TPS38CH subckt copied verbatim from the CD_018 template)
with an ideal 3.3 V supply. PMIC_PGOOD is driven by a PWL source: 13.06 ms lows repeated every 55 ms and every 19.2 ms, 10 cycles.
Checks the CTS2 10 % recovery rule (model discharge rate tau/40 is [E]). Corner Kimm (SDLY 0, STH 2) and Ktyp."""
import re
from pathlib import Path
H = Path(__file__).parent
T = (H / "pdn_template12.cir").read_text()
sub = re.search(r"^\.subckt TPS38CH.*?^\.ends TPS38CH$", T, re.M | re.S).group(0)
fn = re.search(r"^\.func pick3.*$", T, re.M).group(0)
xu = re.search(r"^XU6A .*?\n\+.*?\n", T, re.M | re.S).group(0) + re.search(r"^XU6B1 .*?\n\+.*?\n", T, re.M | re.S).group(0)
K = {"Kimm": (0, 2), "Ktyp": (1, 1)}
Q = []
for per in ("55m", "19.2m"):
    p = float(per[:-1]) * 1e-3; low = 13.06e-3; t0 = 5e-3
    pts = ["0 3.3"]
    for k in range(10):
        a = t0 + k * p
        pts += [f"{a:.6g} 3.3", f"{a+1e-6:.6g} 0.055", f"{a+low:.6g} 0.055", f"{a+low+1e-6:.6g} 3.3"]
    tend = t0 + 10 * p + 80e-3
    for kc, (sd, st) in K.items():
        n = f"S95_harness_S1_{kc}_P{per.replace('.', 'p')}_SIM010"
        s = f"""* {n}: SIM_010 S9-5 HARNESS (block level; NOT netlist evidence). S1 Kimm/Ktyp; PMIC_PGOOD PWL lows 13.06 ms every {per}, 10 cycles; ideal 3V3
* subckt TPS38CH and XU6A/XU6B1 instance lines copied verbatim from pdn_template12.cir (CD_018 pdn.cir sha256 f2179c572a41...)
.param SUPV=1 SDLY={sd} STH={st} SINIT=1
{fn}
{sub}
V33 VDD_3V3 0 3.3
R112 VDD_3V3 SUP_SENSE1 267k
R113 SUP_SENSE1 0 100k
VPG PMIC_PGOOD 0 PWL({' '.join(pts)})
R20 VDD_3V3 NRESET 10k
C70 NRESET 0 100n
{xu}.ic V(NRESET)=3.3
.tran 0 {tend:.6g} 0 20u uic
.options method=gear reltol=1e-4
.save V(NRESET) V(PMIC_PGOOD) V(XU6B1:S) V(XU6B1:R)
.meas tran NR_MIN MIN V(NRESET) FROM=10u TO={tend:.6g}
.meas tran TNR_FALL WHEN V(NRESET)=0.65 FALL=1
.meas tran S2_MAX MAX V(XU6B1:S) FROM=0 TO={tend:.6g}
.end
"""
        (H / f"{n}.cir").write_text(s); Q.append(n)
print(" ".join(Q))
