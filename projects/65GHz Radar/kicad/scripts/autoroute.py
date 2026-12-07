#!/usr/bin/env python3
"""PCB_001: simple two-layer (F.Cu / B.Cu) grid A* router for the DRC 'unconnected items' left after
gen_pcb.py. It never routes RF nets, never enters the antenna keep-outs or the GCPW corridors on L1,
and never places vias inside the antenna keep-outs. Inner layers are planes (not used for routing).
Usage: autoroute.py <drc.json>   (modifies kicad/pcb/radar65.kicad_pcb in place, refills zones)"""
import json, math, re, sys, heapq
import numpy as np
import pcbnew as P
import netparse as NP

PCB = NP.PRJ / "kicad" / "pcb" / "radar65.kicad_pcb"
LOG = json.load(open(NP.PRJ / "kicad" / "reports" / "pcb_build_log.json"))
G = 0.05                                    # grid mm
X0, Y0, X1, Y1 = 100.0, 100.0, 160.0, 150.0
NX, NY = int((X1 - X0) / G) + 1, int((Y1 - Y0) / G) + 1
CLR, W, VIA_D, VIA_DR = 0.16, 0.15, 0.4, 0.2
WIDE = {"SW_B0": 0.4, "SW_B1": 0.4, "SW_B3": 0.4, "VIN_5V": 0.4, "VB3_1V8": 0.4, "VB2_1V0": 0.5, "VDD_1V0_RF": 0.5,
        "VDD_1V2": 0.4, "VDD_3V3": 0.3, "VDD_1V8_RF": 0.3, "VBUS_USB": 0.3, "GND": 0.3}

b = P.LoadBoard(str(PCB))
LAY = {"F": P.F_Cu, "B": P.B_Cu}
mm = P.ToMM
nets = {}
def nid(n):
    if n not in nets: nets[n] = len(nets) + 1
    return nets[n]
grid = {k: np.zeros((NY, NX), dtype=np.int32) for k in LAY}      # 0 free, -1 hard, >0 owner net id (inflated)
novia = np.zeros((NY, NX), dtype=bool)
ci = lambda x: int(round((x - X0) / G)); cj = lambda y: int(round((y - Y0) / G))

def mark_rect(lay, x0, y0, x1, y1, owner, infl):
    i0, i1 = max(0, ci(x0 - infl)), min(NX - 1, ci(x1 + infl)); j0, j1 = max(0, cj(y0 - infl)), min(NY - 1, cj(y1 + infl))
    if i0 > i1 or j0 > j1: return
    g = grid[lay][j0:j1 + 1, i0:i1 + 1]
    if owner == -1: g[:] = -1; return
    m = (g != 0) & (g != owner); g[m] = -1; g[g == 0] = owner
def mark_disc(lay, x, y, r, owner, infl):
    R = r + infl; i0, i1 = max(0, ci(x - R)), min(NX - 1, ci(x + R)); j0, j1 = max(0, cj(y - R)), min(NY - 1, cj(y + R))
    if i0 > i1 or j0 > j1: return
    ii, jj = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1))
    d = np.hypot(X0 + ii * G - x, Y0 + jj * G - y) <= R
    g = grid[lay][j0:j1 + 1, i0:i1 + 1]
    if owner == -1: g[d] = -1; return
    m = d & (g != 0) & (g != owner); g[m] = -1; g[d & (g == 0)] = owner
def mark_seg(lay, xa, ya, xb, yb, r, owner, infl):
    k = max(1, int(math.dist((xa, ya), (xb, yb)) / (G * 2)))
    for t in range(k + 1):
        mark_disc(lay, xa + (xb - xa) * t / k, ya + (yb - ya) * t / k, r, owner, infl)

INF = CLR + W / 2
HOLES = []
def build():
    for g in grid.values(): g[:] = 0
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            if pd.GetAttribute() in (P.PAD_ATTRIB_PTH, P.PAD_ATTRIB_NPTH):
                HOLES.append((mm(pd.GetPosition().x), mm(pd.GetPosition().y), mm(pd.GetDrillSize().x) / 2))
    for t in b.GetTracks():
        if t.Type() == P.PCB_VIA_T:
            v = P.Cast_to_PCB_VIA(t); HOLES.append((mm(v.GetPosition().x), mm(v.GetPosition().y), mm(v.GetDrillValue()) / 2))
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            bb = pd.GetBoundingBox(); n = pd.GetNetname(); o = nid(n) if n else -1
            for k, l in LAY.items():
                if pd.IsOnLayer(l) or pd.GetAttribute() in (P.PAD_ATTRIB_PTH, P.PAD_ATTRIB_NPTH):
                    mark_rect(k, mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()), o, INF)
    for t in b.GetTracks():
        n = t.GetNetname(); o = nid(n) if n else -1
        if t.Type() == P.PCB_VIA_T:
            v = P.Cast_to_PCB_VIA(t); x, y = mm(v.GetPosition().x), mm(v.GetPosition().y); r = mm(v.GetWidth(P.F_Cu)) / 2
            if v.GetViaType() == P.VIATYPE_MICROVIA: mark_disc("F", x, y, r, o, INF)
            else:
                for k in LAY: mark_disc(k, x, y, r, o, INF)
            continue
        for k, l in LAY.items():
            if t.GetLayer() == l:
                mark_seg(k, mm(t.GetStart().x), mm(t.GetStart().y), mm(t.GetEnd().x), mm(t.GetEnd().y), mm(t.GetWidth()) / 2, o, INF)
    # antenna keep-outs: no L1 copper, no vias
    for z in b.Zones():
        if z.GetIsRuleArea():
            bb = z.GetBoundingBox(); mark_rect("F", mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()), -1, INF)
            i0, i1, j0, j1 = ci(mm(bb.GetLeft())) - 6, ci(mm(bb.GetRight())) + 6, cj(mm(bb.GetTop())) - 6, cj(mm(bb.GetBottom())) + 6
            novia[max(0, j0):j1, max(0, i0):i1] = True
    # GCPW corridors on L1 (coplanar ground must stay intact) + BGA area on L1
    for n, pts in LOG["rf_paths"].items():
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]): mark_seg("F", xa, ya, xb, yb, 1.1, -1, 0)
    mark_rect("F", 116.5, 127.5, 127.5, 138.5, -1, 0)
    # board edge
    for k in LAY:
        grid[k][:, :ci(X0 + 0.5)] = -1; grid[k][:, ci(X1 - 0.5):] = -1; grid[k][:cj(Y0 + 0.5), :] = -1; grid[k][cj(Y1 - 0.5):, :] = -1

def route(n, pa, la, pb, lb, w):
    o = nid(n)
    extra = max(0, int(math.ceil((w / 2 - W / 2) / G)))
    def ok(k, i, j):
        if not (0 <= i < NX and 0 <= j < NY): return False
        if extra == 0: v = grid[k][j, i]; return v == 0 or v == o
        g = grid[k][max(0, j - extra):j + extra + 1, max(0, i - extra):i + extra + 1]
        return bool(np.all((g == 0) | (g == o)))
    vr = int(math.ceil((VIA_D / 2 + CLR - INF) / G)) + 1
    def via_ok(i, j):
        if novia[j, i]: return False
        x_, y_ = X0 + i * G, Y0 + j * G
        for hx, hy, hr in HOLES:
            if abs(hx - x_) < 1.0 and abs(hy - y_) < 1.0 and math.dist((hx, hy), (x_, y_)) < hr + VIA_DR / 2 + 0.25: return False
        for k in LAY:
            g = grid[k][max(0, j - vr):j + vr + 1, max(0, i - vr):i + vr + 1]
            if not np.all((g == 0) | (g == o)): return False
        return True
    si, sj, ti, tj = ci(pa[0]), cj(pa[1]), ci(pb[0]), cj(pb[1])
    starts = [(k, si, sj) for k in la]; goals = {(k, ti, tj) for k in lb}
    h = lambda i, j: math.hypot(i - ti, j - tj)
    openq = [(h(si, sj), 0.0, s, None) for s in starts]; came = {}; cost = {s: 0.0 for s in starts}
    nb = [(1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
    it = 0
    while openq:
        f, c, s, par = heapq.heappop(openq)
        if s in came: continue
        came[s] = par; it += 1
        if s in goals or it > 400000: break
        k, i, j = s
        for di, dj, dc in nb:
            t = (k, i + di, j + dj)
            near_end = math.hypot(i + di - ti, j + dj - tj) < 6 or math.hypot(i + di - si, j + dj - sj) < 6
            if t in came or not (ok(k, i + di, j + dj) or (near_end and 0 <= i + di < NX and 0 <= j + dj < NY and grid[k][j + dj, i + di] == o)): continue
            nc = c + dc
            if nc < cost.get(t, 1e18): cost[t] = nc; heapq.heappush(openq, (nc + h(i + di, j + dj), nc, t, s))
        ko = "B" if k == "F" else "F"
        t = (ko, i, j)
        if t not in came and via_ok(i, j) and ok(ko, i, j):
            nc = c + 25
            if nc < cost.get(t, 1e18): cost[t] = nc; heapq.heappush(openq, (nc + h(i, j), nc, t, s))
    if s not in goals: return None
    path = []
    while s is not None: path.append(s); s = came[s]
    return path[::-1]

def commit(n, path, w, pa=None, pb=None):
    net = b.FindNet(n); o = nid(n)
    segs, vias = [], []
    cur = [path[0]]
    for a, c in zip(path, path[1:]):
        if a[0] != c[0]: vias.append((a[1], a[2])); segs.append(cur); cur = [c]; continue
        cur.append(c)
    segs.append(cur)
    for sg in segs:
        if len(sg) < 2: continue
        k = sg[0][0]; pts = [sg[0]]
        for p_ in sg[1:-1]:
            pass
        # compress collinear runs
        comp = [sg[0]]
        for idx in range(1, len(sg) - 1):
            d1 = (sg[idx][1] - comp[-1][1], sg[idx][2] - comp[-1][2]); d2 = (sg[idx + 1][1] - sg[idx][1], sg[idx + 1][2] - sg[idx][2])
            if d1[0] * d2[1] - d1[1] * d2[0] != 0: comp.append(sg[idx])
        comp.append(sg[-1])
        pts_ = [(X0 + q[1] * G, Y0 + q[2] * G) for q in comp]
        if pa is not None and sg is segs[0]: pts_.insert(0, pa)          # PCB_002: exact pad/track end points
        if pb is not None and sg is segs[-1]: pts_.append(pb)
        for (ax_, ay_), (cx_, cy_) in zip(pts_, pts_[1:]):
            if abs(ax_ - cx_) < 1e-6 and abs(ay_ - cy_) < 1e-6: continue
            t = P.PCB_TRACK(b); t.SetStart(P.VECTOR2I(P.FromMM(ax_), P.FromMM(ay_)))
            t.SetEnd(P.VECTOR2I(P.FromMM(cx_), P.FromMM(cy_))); t.SetWidth(P.FromMM(w))
            t.SetLayer(LAY[k]); t.SetNet(net); b.Add(t)
            mark_seg(k, ax_, ay_, cx_, cy_, w / 2, o, INF)
    for i, j in vias:
        v = P.PCB_VIA(b); v.SetPosition(P.VECTOR2I(P.FromMM(X0 + i * G), P.FromMM(Y0 + j * G))); v.SetNet(net)
        v.SetViaType(P.VIATYPE_THROUGH); v.SetLayerPair(P.F_Cu, P.B_Cu); v.SetWidth(P.FromMM(VIA_D)); v.SetDrill(P.FromMM(VIA_DR)); b.Add(v)
        for k in LAY: mark_disc(k, X0 + i * G, Y0 + j * G, VIA_D / 2, o, INF)
        HOLES.append((X0 + i * G, Y0 + j * G, VIA_DR / 2))

THRU = {}
def thru_at(n, x, y):
    return any(math.dist((x, y), q) < 0.05 for q in THRU.get(n, []))
def layers_of(desc, n=None, pos=None):
    if "F.Cu - " in desc or "PTH" in desc: return ["F", "B"]
    if pos is not None and thru_at(n, *pos): return ["F", "B"]
    if "on F.Cu" in desc: return ["F"]
    if "on B.Cu" in desc: return ["B"]
    return None

drc = json.load(open(sys.argv[1]))
build()
for t in b.GetTracks():
    if t.Type() == P.PCB_VIA_T and P.Cast_to_PCB_VIA(t).GetViaType() == P.VIATYPE_THROUGH:
        THRU.setdefault(t.GetNetname(), []).append((mm(t.GetPosition().x), mm(t.GetPosition().y)))
done, failed = [], []
pairs = []
for u in drc["unconnected_items"]:
    a, c = u["items"]
    n = re.search(r"\[([^\]]+)\]", a["description"]).group(1)
    if n.startswith("RF_") or a["description"].startswith("Zone") or c["description"].startswith("Zone"): failed.append((n, "zone/rf")); continue
    la, lc = layers_of(a["description"], n, (a["pos"]["x"], a["pos"]["y"])), layers_of(c["description"], n, (c["pos"]["x"], c["pos"]["y"]))
    if not la or not lc: failed.append((n, "inner-layer item")); continue
    pairs.append((math.dist((a["pos"]["x"], a["pos"]["y"]), (c["pos"]["x"], c["pos"]["y"])), n, (a["pos"]["x"], a["pos"]["y"]), la, (c["pos"]["x"], c["pos"]["y"]), lc))
prio = lambda p: (0 if p[1].startswith(("SW_B", "VB", "VDD_1V0", "VIN")) else 1 if p[1].startswith(("CLK", "VDD", "VOUT", "VBGAP")) else 2, p[0])
for d_, n, pa, la, pb, lb in sorted(pairs, key=prio):
    w = WIDE.get(n, W)
    p = route(n, pa, la, pb, lb, w)
    if p is None and w > W: p = route(n, pa, la, pb, lb, W); w = W
    if p is None: failed.append((n, f"no path {pa}->{pb}")); continue
    commit(n, p, w, pa, pb); done.append(n)
P.ZONE_FILLER(b).Fill(b.Zones())
P.SaveBoard(str(PCB), b)
json.dump(dict(routed=done, failed=failed), open(NP.PRJ / "kicad" / "reports" / "autoroute_log.json", "w"), indent=1)
print("routed", len(done), "failed", len(failed))
