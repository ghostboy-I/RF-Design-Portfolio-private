#!/usr/bin/env python3
"""SIM_002 post-processing (copied from SIM_001 rawfft.py, method unchanged): read an LTspice binary .raw (transient, no .step), Blackman-window FFT on a time window,
compare spectral lines at the U1 pins with SWRS219F Table 7-2 (rms of a sinusoid). Also plots waveforms.
Usage: rawfft.py <raw> [--t0 0.35e-3 --t1 0.6e-3] [--json out.json] [--png out.png]
Limit rule (simulation_handoff.md S2): limit at the Table 7-2 frequencies; between table points the LOWER-frequency
neighbour's value applies (and for the whole fsw band 3.6-4.4 MHz, including 4.4 MHz itself, the 2.2 MHz value, per handoff S2); above 6.6 MHz the 6.6 MHz value is extended
(assumption, the table stops at 6.6 MHz); below 137.5 kHz no limit (reported only)."""
import argparse, json, sys
import numpy as np
TF = [137.5e3, 275e3, 550e3, 1.1e6, 2.2e6, 4.4e6, 6.6e6]
LIM = {"1V0": [7, 5, 3, 2, 11, 13, 22], "1V8": [83, 21, 11, 6, 13, 19, 29]}
def read_raw(p):
    b = open(p, "rb").read()
    key = "Binary:\n".encode("utf-16-le")
    i = b.find(key); hdr = b[:i].decode("utf-16-le"); data = b[i + len(key):]
    lines = hdr.splitlines(); nv = int([l for l in lines if l.startswith("No. Variables")][0].split(":")[1])
    npnt = int([l for l in lines if l.startswith("No. Points")][0].split(":")[1])
    flags = [l for l in lines if l.startswith("Flags")][0]
    vi = lines.index("Variables:"); names = [lines[vi + 1 + k].split("\t")[2] for k in range(nv)]
    if "double" in flags:
        a = np.frombuffer(data[:npnt * nv * 8], dtype="<f8").reshape(npnt, nv); t = np.abs(a[:, 0]); v = a[:, 1:]
    else:
        rec = np.dtype([("t", "<f8"), ("v", "<f4", (nv - 1,))]); a = np.frombuffer(data[:npnt * rec.itemsize], dtype=rec)
        t = np.abs(a["t"]); v = a["v"].astype(float)
    return t, {n: v[:, k] for k, n in enumerate(names[1:])}
def limit_at(f, rail):
    if f < TF[0] * 0.98: return None
    if 3.6e6 * 0.99 <= f <= 4.4e6 * 1.01: return LIM[rail][4]  # handoff S2: fsw band 3.6-4.4 MHz uses the 2.2 MHz (lower-neighbour) value
    k = max(j for j in range(len(TF)) if TF[j] <= f * 1.02)
    return LIM[rail][k]
def spectrum(t, y, t0, t1, dt=0.5e-9):
    tu = np.arange(t0, t1, dt); yu = np.interp(tu, t, y)
    yu = yu - np.polyval(np.polyfit(tu - t0, yu, 1), tu - t0)  # remove DC + linear drift
    w = np.blackman(len(yu)); X = np.fft.rfft(yu * w); f = np.fft.rfftfreq(len(yu), dt)
    amp_rms = 2 * np.abs(X) / w.sum() / np.sqrt(2)
    return f, amp_rms
def peaks(f, a, fmax=50e6):
    m = (f > 50e3) & (f < fmax); idx = np.where(m)[0]
    pk = [i for i in idx if a[i] >= a[i - 1] and a[i] >= a[i + 1]]
    return f[pk], a[pk]
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("raw"); ap.add_argument("--t0", type=float, default=0.35e-3)
    ap.add_argument("--t1", type=float, default=0.6e-3); ap.add_argument("--json"); ap.add_argument("--png"); a = ap.parse_args()
    t, V = read_raw(a.raw); out = {"raw": a.raw, "window_s": [a.t0, a.t1], "nodes": {}}
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 2, figsize=(13, 8)); ax = ax.ravel()
    for j, (node, rail) in enumerate([("V(vdd_1v0_rf)", "1V0"), ("V(vdd_1v8_rf)", "1V8"), ("V(vdd_1v8_vco)", "1V8"), ("V(vdd_1v8_clk)", "1V8")]):
        key = [k for k in V if k.lower() == node.lower()][0]; f, amp = spectrum(t, V[key], a.t0, a.t1)
        fp, ap_ = peaks(f, amp); worst = None; table = []
        for fx, ax_ in zip(fp, ap_):
            L = limit_at(fx, rail)
            if L is None or ax_ < 1e-10: continue
            mdb = 20 * np.log10(L * 1e-6 / ax_)
            if worst is None or mdb < worst["margin_dB"]: worst = {"f_Hz": float(fx), "uVrms": float(ax_ * 1e6), "limit_uVrms": L, "margin_dB": float(mdb)}
        for k, ft in enumerate(TF):  # value at the table frequencies (max within +/-3 %)
            m = (f > ft * 0.97) & (f < ft * 1.03); v = float(amp[m].max())
            table.append({"f_Hz": ft, "uVrms": v * 1e6, "limit_uVrms": LIM[rail][k], "margin_dB": float(20 * np.log10(LIM[rail][k] * 1e-6 / max(v, 1e-12)))})
        top = sorted(zip(ap_, fp), reverse=True)[:6]
        out["nodes"][key] = {"rail_limit_set": rail, "worst_line": worst, "at_table_freqs": table,
                             "largest_lines": [{"f_Hz": float(x), "uVrms": float(y * 1e6)} for y, x in top],
                             "floor_uVrms_median_0.1-3MHz": float(np.median(amp[(f > 1e5) & (f < 3e6)]) * 1e6)}
        m = (f > 20e3) & (f < 50e6); ax[j].loglog(f[m], amp[m] * 1e6, lw=0.6, label="simulated (rms per line)")
        ax[j].step(TF + [50e6], LIM[rail] + [LIM[rail][-1]], where="post", color="r", label="Table 7-2 limit (lower-neighbour rule)")
        ax[j].set_title(f"{key}  worst margin {worst['margin_dB']:.1f} dB @ {worst['f_Hz']/1e6:.3f} MHz" if worst else key)
        ax[j].set_xlabel("Hz"); ax[j].set_ylabel("uVrms"); ax[j].grid(True, which="both", alpha=0.3); ax[j].legend(fontsize=7); ax[j].set_ylim(1e-4, 1e4)
    fig.suptitle(f"{a.raw.split('/')[-1]}  LTspice transient, Blackman FFT {a.t0*1e3:.2f}-{a.t1*1e3:.2f} ms (SIM_006 rev 0.5-draft CD_014, LTspice 26.1.1)")
    fig.tight_layout()
    if a.png: fig.savefig(a.png, dpi=110)
    s = json.dumps(out, indent=1)
    if a.json: open(a.json, "w").write(s)
    for k, v in out["nodes"].items():
        w = v["worst_line"]; print(f"{k}: worst {w['uVrms']:.3f} uVrms @ {w['f_Hz']/1e6:.4f} MHz, limit {w['limit_uVrms']}, margin {w['margin_dB']:.1f} dB; floor {v['floor_uVrms_median_0.1-3MHz']:.4f} uV")
