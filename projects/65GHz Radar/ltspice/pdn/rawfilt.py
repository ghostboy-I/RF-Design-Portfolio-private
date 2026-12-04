#!/usr/bin/env python3
"""SIM_001: min/max of rail voltages in a switching load-step raw after a rolling median (artefact rejection), plus count of
rejected spike points. Cross-check only; pass/fail comes from the averaged-model .meas results. Usage: rawfilt.py <raw> [t0 t1]"""
import sys, json, numpy as np
sys.path.insert(0, ".")
from rawfft import read_raw
raw = sys.argv[1]; t0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0.45e-3; t1 = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0e-3
t, V = read_raw(raw); dt = 1e-9; tu = np.arange(t0, t1, dt); W = 21  # 20 ns window
out = {"raw": raw, "window_s": [t0, t1], "median_window_ns": 20}
for n in ["V(vdd_1v0_rf)", "V(vb2_1v0)", "V(vdd_1v8_rf)", "V(vdd_1v8_vco)", "V(vdd_1v8_clk)", "V(vdd_1v2)", "V(vdd_3v3)", "V(vin_5v)"]:
    k = [x for x in V if x.lower() == n.lower()][0]; y = np.interp(tu, t, V[k])
    from numpy.lib.stride_tricks import sliding_window_view
    med = np.median(sliding_window_view(np.pad(y, W // 2, mode="edge"), W), axis=1)
    nspk = int(np.sum(np.abs(y - med) > 0.02))
    out[k] = {"raw_min": float(y.min()), "raw_max": float(y.max()), "filt_min": float(med.min()), "filt_max": float(med.max()), "points_>20mV_from_median": nspk}
    print(f"{k:16s} raw {y.min():.4f}..{y.max():.4f}  filtered {med.min():.4f}..{med.max():.4f}  spike pts {nspk}")
json.dump(out, open(raw.replace(".raw", "_filtered.json"), "w"), indent=1)
