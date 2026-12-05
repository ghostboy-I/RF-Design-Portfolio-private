#!/usr/bin/env python3
"""SIM_003 S12 (from SIM_002 s12.py): chirp-synchronous lines at the harmonics of the chirp rate nearest 137.5 / 275 kHz (and the handoff
lines 11.2 / 134.7 / 269.4 kHz for the baseline chirp), on VDD_1V0_RF, VDD_1V8_RF, VCO, CLK; VCO/RF and CLK/RF ratios.
Window: N whole chirp periods from the first chirp + 1 period, Hann, single-bin DFT. Usage: s12.py <raw> <period_s> <t_first_chirp> <nper>"""
import sys, numpy as np
from rawtr import read
st, t, V = read(sys.argv[1])[0]; Tc = float(sys.argv[2]); t0 = float(sys.argv[3]) + Tc; n = int(sys.argv[4])
tu = np.arange(t0, t0 + n*Tc, 2e-9); fr = 1/Tc
def line(nm, f):
    y = np.interp(tu, t, V[nm]); y = y - y.mean(); w = np.hanning(len(y))
    return abs(np.sum(y*w*np.exp(-2j*np.pi*f*tu))) * 2 / w.sum() / np.sqrt(2)
hs = sorted({1, round(137.5e3/fr), round(275e3/fr)} | ({12, 24} if abs(Tc-89.1e-6) < 1e-7 else set()))
for h in hs:
    f = h*fr; r10, rf, vco, clk = (line(x, f) for x in ("v(vdd_1v0_rf)", "v(vdd_1v8_rf)", "v(vdd_1v8_vco)", "v(vdd_1v8_clk)"))
    tag = " <- nearest 137.5 kHz (limit +3 dB)" if h == round(137.5e3/fr) else (" <- nearest 275 kHz (limit 0 dB)" if h == round(275e3/fr) else "")
    print(f"h{h} {f/1e3:.2f} kHz: 1V0 {r10*1e6:.1f} uVrms, 1V8_RF {rf*1e6:.1f}, VCO {vco*1e6:.1f}, CLK {clk*1e6:.1f}; VCO/RF {20*np.log10(vco/rf):+.2f} dB CLK/RF {20*np.log10(clk/rf):+.2f} dB{tag}")
