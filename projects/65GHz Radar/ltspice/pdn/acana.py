#!/usr/bin/env python3
"""SIM_001: analyse S4_ac_rev0.3.raw (stepped AC, complex). Prints peak/notch values with frequency per step; plots."""
import numpy as np, json, re, sys
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
p = sys.argv[1]; b = open(p, "rb").read(); key = "Binary:\n".encode("utf-16-le"); i = b.find(key)
hdr = b[:i].decode("utf-16-le"); L = hdr.splitlines()
nv = int([l for l in L if l.startswith("No. Variables")][0].split(":")[1]); npnt = int([l for l in L if l.startswith("No. Points")][0].split(":")[1])
vi = L.index("Variables:"); names = [L[vi + 1 + k].split("\t")[2] for k in range(nv)]
a = np.frombuffer(b[i + len(key):][:npnt * nv * 16], dtype="<c16").reshape(npnt, nv)
f = a[:, 0].real; starts = [0] + [k for k in range(1, npnt) if f[k] < f[k - 1]] + [npnt]
steps = re.findall(r"^\.step (.+)$", open(p.replace(".raw", ".log"), errors="replace").read(), re.M)
res = []
for s in range(len(starts) - 1):
    sl = slice(starts[s], starts[s + 1]); ff = f[sl]; r = {"step": steps[s]}
    for n in names[1:]:
        m = np.abs(a[sl, names.index(n)]); k = int(np.argmax(m))
        r[n] = {"peak": float(m[k]), "f_peak": float(ff[k]), "at4M": float(np.interp(4e6, ff, m)), "at3M6": float(np.interp(3.6e6, ff, m)), "at4M4": float(np.interp(4.4e6, ff, m))}
    res.append(r)
json.dump(res, open("S4_ac_rev0.3_summary.json", "w"), indent=1)
lab = {0: "nom", 1: "C x0.8", 2: "L x1.3", 3: "L x0.7", 4: "ESR x2", 5: "PESR 20m", 6: "PESR 80m", 7: "no C33/C52", 8: "C.8 L1.3 P80", 9: "C.8 L.7 ESRx2 P80", 10: "noC33 C.8 L.7"}
for r in res:
    mode = int(re.search(r"mode=(\d)", r["step"]).group(1)); c = int(re.search(r"corner=(\d+)", r["step"]).group(1))
    db = lambda x: 20 * np.log10(x)
    if mode == 0:
        print(f"H  c{c:2d} {lab[c]:18s} 1V0 pk {db(r['V(vdd_1v0_rf)']['peak']):+5.2f} dB @{r['V(vdd_1v0_rf)']['f_peak']/1e3:6.1f}k  H3.6/4/4.4M {db(r['V(vdd_1v0_rf)']['at3M6']):6.1f}/{db(r['V(vdd_1v0_rf)']['at4M']):6.1f}/{db(r['V(vdd_1v0_rf)']['at4M4']):6.1f} | 1V8 pk {db(r['V(vdd_1v8_rf)']['peak']):+5.2f} @{r['V(vdd_1v8_rf)']['f_peak']/1e3:6.1f}k H {db(r['V(vdd_1v8_rf)']['at3M6']):6.1f}/{db(r['V(vdd_1v8_rf)']['at4M']):6.1f}/{db(r['V(vdd_1v8_rf)']['at4M4']):6.1f} | VCO H4M {db(r['V(vdd_1v8_vco)']['at4M']):6.1f} CLK {db(r['V(vdd_1v8_clk)']['at4M']):6.1f}")
    elif mode == 1:
        print(f"Zp c{c:2d} {lab[c]:18s} 1V0 |Z|pk {r['V(vdd_1v0_rf)']['peak']*1e3:6.1f} mohm @{r['V(vdd_1v0_rf)']['f_peak']/1e3:6.1f}k | 1V8 {r['V(vdd_1v8_rf)']['peak']*1e3:6.1f} mohm @{r['V(vdd_1v8_rf)']['f_peak']/1e3:6.1f}k")
    else:
        sl = slice(starts[res.index(r)], starts[res.index(r) + 1]); ff = f[sl]
        out = []
        for n in ("V(vb2_1v0)", "V(vb3_1v8)"):
            z = a[sl, names.index(n)]
            for fx in (30e3, 100e3, 300e3, 1e6):
                zz = np.interp(fx, ff, z.real) + 1j * np.interp(fx, ff, z.imag); ceff = -1 / (2 * np.pi * fx * (1 / zz).imag) if (1/zz).imag != 0 else 0
                ceff = (1 / zz).imag / (2 * np.pi * fx)
                out.append(f"{n[2:5]} {fx/1e3:.0f}k |Z| {abs(zz)*1e3:6.1f}m Ceff {ceff*1e6:6.1f}u")
        print(f"Zb c{c:2d} {lab[c]:18s} " + " ; ".join(out))
# plots
fig, ax = plt.subplots(1, 3, figsize=(16, 5))
for s in range(len(starts) - 1):
    mode = int(re.search(r"mode=(\d)", steps[s]).group(1)); c = int(re.search(r"corner=(\d+)", steps[s]).group(1))
    if c not in (0, 6, 7, 9): continue
    sl = slice(starts[s], starts[s + 1])
    for n, ls in (("V(vdd_1v0_rf)", "-"), ("V(vdd_1v8_rf)", "--")):
        if mode == 2: n = "V(vb2_1v0)" if "1v0" in n else "V(vb3_1v8)"
        y = np.abs(a[sl, names.index(n)]); ax[mode].semilogx(f[sl], 20 * np.log10(y) if mode == 0 else y * 1e3, ls, lw=1, label=f"{n} {lab[c]}")
ax[0].axhline(-41.3, color="r", lw=0.7); ax[0].axhline(-43.1, color="m", lw=0.7); ax[0].set_title("S4 H(f) = V(pin)/V(buck node), dB (red -41.3, magenta -43.1 at fsw)")
ax[1].set_title("S4 |Z(f)| at U1 pins, mohm (buck = ideal + 3 mohm)"); ax[2].set_title("|Z(f)| seen at buck output node (buck open), mohm"); ax[2].set_yscale("log")
for x in ax: x.grid(True, which="both", alpha=0.3); x.legend(fontsize=6); x.set_xlabel("Hz")
fig.suptitle("S4_ac_rev0.3 - LTspice 26.1.1 - SIM_001 rev 0.3 pre-G3 exploratory"); fig.tight_layout(); fig.savefig("../waveforms/S4_ac_rev0.3.png", dpi=110)
# local peak of the buck-node impedance (MODE 2) in 20 kHz - 2 MHz
print("Buck-node impedance local peak (20k-2MHz), PDN-3:")
for s in range(len(starts) - 1):
    if "mode=2" not in steps[s]: continue
    c = int(re.search(r"corner=(\d+)", steps[s]).group(1)); sl = slice(starts[s], starts[s + 1]); ff = f[sl]; m = (ff > 2e4) & (ff < 2e6)
    o = []
    for n in ("V(vb2_1v0)", "V(vb3_1v8)"):
        z = np.abs(a[sl, names.index(n)])[m]; k = int(np.argmax(z)); o.append(f"{n} {z[k]*1e3:6.1f} mohm @ {ff[m][k]/1e3:6.1f} kHz")
    print(f"  c{c:2d} {lab[c]:18s} " + " | ".join(o))
