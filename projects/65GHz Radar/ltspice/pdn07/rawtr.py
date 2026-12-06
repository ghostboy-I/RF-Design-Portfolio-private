"""SIM_002: stepped transient raw reader -> list of (step, t, {name: array})."""
import numpy as np, re
def read(p):
    b = open(p, "rb").read(); key = "Binary:\n".encode("utf-16-le"); i = b.find(key)
    L = b[:i].decode("utf-16-le").splitlines()
    nv = int([l for l in L if l.startswith("No. Variables")][0].split(":")[1]); npnt = int([l for l in L if l.startswith("No. Points")][0].split(":")[1])
    flags = [l for l in L if l.startswith("Flags")][0]; vi = L.index("Variables:"); names = [L[vi+1+k].split("\t")[2].lower() for k in range(nv)]
    d = b[i+len(key):]
    if "double" in flags: a = np.frombuffer(d[:npnt*nv*8], dtype="<f8").reshape(npnt, nv); t = np.abs(a[:, 0]); v = a[:, 1:]
    else:
        rec = np.dtype([("t", "<f8"), ("v", "<f4", (nv-1,))]); a = np.frombuffer(d[:npnt*rec.itemsize], dtype=rec); t = np.abs(a["t"]); v = a["v"].astype(float)
    st = [0] + [k for k in range(1, npnt) if t[k] < t[k-1]] + [npnt]
    try: steps = re.findall(r"^\.step (.+)$", open(re.sub(r"(\.hung)?\.raw$", "", p) + ".log", errors="replace").read(), re.M)
    except OSError: steps = []
    return [(steps[s] if s < len(steps) else "-", t[st[s]:st[s+1]], {n: v[st[s]:st[s+1], k] for k, n in enumerate(names[1:])}) for s in range(len(st)-1)]
