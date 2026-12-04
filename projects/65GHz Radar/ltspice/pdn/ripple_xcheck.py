#!/usr/bin/env python3
"""SIM_001 cross-check: pin line predicted = buck-node line (transient FFT) x |H(f)| (S4 AC, corner 0) vs pin line from the
transient FFT directly. Agreement shows the uV-level transient result is not numerical noise. Usage: ripple_xcheck.py <ripple raw> <fsw>"""
import sys, re, numpy as np
sys.path.insert(0, ".")
from rawfft import read_raw, spectrum
raw, fsw = sys.argv[1], float(sys.argv[2])
t, V = read_raw(raw)
p = "S4_ac_rev0.3.raw"; b = open(p, "rb").read(); key = "Binary:\n".encode("utf-16-le"); i = b.find(key)
L = b[:i].decode("utf-16-le").splitlines(); nv = int([l for l in L if l.startswith("No. Variables")][0].split(":")[1]); npnt = int([l for l in L if l.startswith("No. Points")][0].split(":")[1])
vi = L.index("Variables:"); names = [L[vi + 1 + k].split("\t")[2] for k in range(nv)]
a = np.frombuffer(b[i + len(key):][:npnt * nv * 16], dtype="<c16").reshape(npnt, nv); f = a[:, 0].real
st = [0] + [k for k in range(1, npnt) if f[k] < f[k - 1]] + [npnt]; sl = slice(st[0], st[1]); fa = f[sl]   # step 1 = mode 0 corner 0
for src, pin in (("V(vb2_1v0)", "V(vdd_1v0_rf)"), ("V(vb3_1v8)", "V(vdd_1v8_rf)"), ("V(vb3_1v8)", "V(vdd_1v8_vco)")):
    fs, As = spectrum(t, V[src], 0.35e-3, 0.6e-3); fp, Ap = spectrum(t, V[pin], 0.35e-3, 0.6e-3)
    H = np.abs(a[sl, names.index(pin)]) / np.abs(a[sl, names.index(src)])
    row = []
    for n in (1, 2, 3):
        fx = n * fsw; m = (fs > fx * 0.98) & (fs < fx * 1.02)
        s_ = As[m].max(); p_ = Ap[m].max(); h = np.interp(fx, fa, H)
        row.append(f"{n}xfsw: node {s_*1e3:.3f} mVrms x H {20*np.log10(h):.1f} dB -> {s_*h*1e6:.2f} uV pred, {p_*1e6:.2f} uV sim ({20*np.log10(p_/(s_*h)):+.1f} dB)")
    print(pin, " | ".join(row))
