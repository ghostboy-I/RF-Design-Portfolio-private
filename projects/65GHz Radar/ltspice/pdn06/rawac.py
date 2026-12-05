"""SIM_002: read stepped complex LTspice .raw -> list of (stepstr, f, {name: complex array})."""
import numpy as np, re
def read(p):
    b = open(p, "rb").read(); key = "Binary:\n".encode("utf-16-le"); i = b.find(key)
    L = b[:i].decode("utf-16-le").splitlines()
    nv = int([l for l in L if l.startswith("No. Variables")][0].split(":")[1]); npnt = int([l for l in L if l.startswith("No. Points")][0].split(":")[1])
    vi = L.index("Variables:"); names = [L[vi + 1 + k].split("\t")[2].lower() for k in range(nv)]
    a = np.frombuffer(b[i + len(key):][:npnt * nv * 16], dtype="<c16").reshape(npnt, nv)
    f = a[:, 0].real; st = [0] + [k for k in range(1, npnt) if f[k] < f[k - 1]] + [npnt]
    steps = re.findall(r"^\.step (.+)$", open(p[:-4] + ".log", errors="replace").read(), re.M)
    out = []
    for s in range(len(st) - 1):
        sl = slice(st[s], st[s + 1]); out.append((steps[s] if s < len(steps) else str(s), f[sl], {n: a[sl, k] for k, n in enumerate(names)}))
    return out
