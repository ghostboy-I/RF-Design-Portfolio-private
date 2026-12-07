"""Rebuild connectivity from full_board.asc geometry (LTspice rules: wires join at endpoints,
and an endpoint or pin lying on a segment joins it) and compare with system_topology.net."""
import pathlib, re, collections
here = pathlib.Path(__file__).resolve().parent
L = (here/"full_board.asc").read_text(encoding="latin-1").splitlines()
W = [tuple(map(int, l.split()[1:5])) for l in L if l.startswith("WIRE")]
par = {}
def f(a):
    while par.setdefault(a, a) != a: par[a] = par[par[a]]; a = par[a]
    return a
def u(a, b): par[f(a)] = f(b)
for x1,y1,x2,y2 in W: u((x1,y1),(x2,y2))
pts = {(x1,y1) for x1,y1,_,_ in W} | {(x2,y2) for _,_,x2,y2 in W}
pins = {}  # (x,y) -> (ref,pinname)
sym = None
for l in L:
    if l.startswith("SYMBOL"): _, s, x, y, _ = l.split(); sym = (s, int(x), int(y))
    elif l.startswith("SYMATTR InstName") and sym:
        ref = l.split()[2]
        a = (here/f"{sym[0]}.asy").read_text(encoding="latin-1").splitlines()
        cur = None
        for m in a:
            if m.startswith("PIN "): cur = (sym[1]+int(m.split()[1]), sym[2]+int(m.split()[2]))
            elif m.startswith("PINATTR PinName"): pins[cur] = (ref, m.split(None,2)[2]); pts.add(cur)
# endpoint/pin lying strictly inside a segment joins it
by_v = collections.defaultdict(list); by_h = collections.defaultdict(list)
for w in W:
    x1,y1,x2,y2 = w
    (by_v if x1==x2 else by_h)[x1 if x1==x2 else y1].append(w)
for (px,py) in pts:
    for x1,y1,x2,y2 in by_v.get(px,[]):
        if min(y1,y2) <= py <= max(y1,y2): u((px,py),(x1,y1))
    for x1,y1,x2,y2 in by_h.get(py,[]):
        if min(x1,x2) <= px <= max(x1,x2): u((px,py),(x1,y1))
got = collections.defaultdict(set)
for pt,(ref,pn) in pins.items(): got[f(pt)].add(f"{ref}.{pn}")
want = collections.defaultdict(set)
for l in open(here.parents[1]/"circuit_design/system_topology.net"):
    if l.startswith("## NET"): break
    if l.startswith("#") or l.count("|") < 4: continue
    fs = [x.strip() for x in l.partition("#")[0].split("|")]
    for t in fs[4].split():
        if "=" in t:
            pn, n = t.split("=",1); n = n.split(":")[0]
            if n != "NC": want[n].add(f"{fs[0]}.{pn}")
nc = {f"{fs[0]}.{t.split('=')[0]}" for l in open(here.parents[1]/"circuit_design/system_topology.net") if l.count("|")>=4 and not l.startswith("#") for fs in [[x.strip() for x in l.partition("#")[0].split("|")]] for t in fs[4].split() if t.split("=",1)[-1].startswith("NC")}
gs = sorted((frozenset(g) for g in got.values() if not g <= nc), key=sorted); ws = sorted(map(frozenset, want.values()), key=sorted)
ok = set(gs) == set(ws)
print("wires", len(W), "pins", len(pins), "groups drawn", len(gs), "nets wanted", len(ws), "MATCH" if ok else "MISMATCH")
if not ok:
    for g in set(gs) - set(ws): print(" extra/merged:", sorted(g)[:8])
    for g in set(ws) - set(gs): print(" missing:", sorted(g)[:8])
