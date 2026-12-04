#!/usr/bin/env python3
"""SIM_002 S12: chirp-rate lines (TC 89.1 us -> 11.22 kHz; handoff O-1 lines 134.7/269.4 kHz) at VDD_1V8_RF/VCO/CLK; VCO/RF and CLK/RF line ratio.
Window 0.5-0.9455 ms (5 chirp periods), Hann, single-bin DFT at each target frequency (exact projection)."""
import sys, numpy as np
from rawtr import read
st, t, V = read(sys.argv[1])[0]
t0, t1 = 0.5e-3, 0.5e-3 + 5*89.1e-6; tu = np.arange(t0, t1, 2e-9)
def line(n, f):
    y = np.interp(tu, t, V[n]); y = y - y.mean(); w = np.hanning(len(y))
    return abs(np.sum(y*w*np.exp(-2j*np.pi*f*tu))) * 2 / w.sum() / np.sqrt(2)
for f in (134.7e3, 269.4e3):
    rf, vco, clk = (line(n, f) for n in ("v(vdd_1v8_rf)", "v(vdd_1v8_vco)", "v(vdd_1v8_clk)"))
    print(f"{f/1e3:.1f} kHz: RF {rf*1e6:.1f} uVrms VCO {vco*1e6:.1f} CLK {clk*1e6:.1f}; VCO/RF {20*np.log10(vco/rf):+.2f} dB CLK/RF {20*np.log10(clk/rf):+.2f} dB")
