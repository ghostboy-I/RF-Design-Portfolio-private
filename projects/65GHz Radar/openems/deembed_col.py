# De-embed column input impedance (at QWT input and at patch-1 edge) from the MSL-port Zin
# using EM-0 line data (GCPW 50.2 ohm/eeff 2.65; MSL 0.232: 50.65/2.80; QWT lines per EM-0).
import numpy as np, sys
c = 3e8
d = np.loadtxt(sys.argv[1], delimiter=','); f = d[:, 0]*1e9; Z = d[:, 2]+1j*d[:, 3]
Zq, eq, lq = float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
def back(Z, Z0, ee, l):
    t = np.tan(2*np.pi*f*np.sqrt(ee)/c*l*1e-3); return Z0*(Z-1j*Z0*t)/(Z0-1j*Z*t)
Zi = back(back(Z, 50.2, 2.65, 3.0), 50.65, 2.80, 0.15); Ze = back(Zi, Zq, eq, lq)
for i in range(0, len(f), int(sys.argv[5]) if len(sys.argv) > 5 else 8):
    print('%.2f  Zqwt_in %6.1f %+6.1fj   Zpatch1_edge %6.1f %+6.1fj' % (f[i]/1e9, Zi[i].real, Zi[i].imag, Ze[i].real, Ze[i].imag))
