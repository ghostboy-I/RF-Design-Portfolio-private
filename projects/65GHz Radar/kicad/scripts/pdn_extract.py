#!/usr/bin/env python3
"""PCB_002: DC path-resistance extraction for layout constraints LC-1 and LC-2 on the real board copper.

Method (2.5-D finite-difference, per-layer sheet model):
- Every copper layer is rasterised on an h x h grid (default 0.05 mm) for one net: filled zones, tracks, pads.
- Neighbouring copper cells on a layer are joined by one sheet square: R = rho / t (t = layer copper thickness
  from the stack-up in setup_project.py).
- Through vias / plated pad holes of the net join the cell under the via on consecutive copper layers with the
  barrel resistance of the dielectric span between them: R = rho * l / (pi/4 * ((d + 2 t_p)^2 - d^2)),
  finished hole d, plating t_p = 20 um (IPC-6012 class 2 average minimum; conservative, via fill not credited).
- Source = cells under the named source pad(s) at V = 1; sink = cells under the U1 ball lands of the net, held at
  V = 0 together (die-side balls treated as one equipotential node, i.e. the path resistance to the ball group).
- R = 1 / I_total. rho = 1.72e-8 ohm m at 20 C; the 60 C value (+15.6 %, alpha 0.0039/K) is also reported.
Limits of the model: no skin effect (DC), via pads treated as points (1 cell), spreading inside the 0.32 mm
ball land not resolved below the grid; ball solder joint and die bump resistance not included (not layout)."""
import json, math, sys
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl
from matplotlib.path import Path as MPath
import pcbnew as P
import netparse as NP

RHO = 1.72e-8 * 1e3          # ohm*mm
TP = 0.020                    # mm via plating
T = {"F.Cu": 0.035, "In1.Cu": 0.018, "In2.Cu": 0.070, "In3.Cu": 0.070, "In4.Cu": 0.035, "B.Cu": 0.035}
LAYERS = ["F.Cu", "In1.Cu", "In2.Cu", "In3.Cu", "In4.Cu", "B.Cu"]
# z of the copper mid-planes (mm) from the stack-up: F 0.035 | 0.102 | In1 0.018 | 0.20 | In2 0.035 | 0.20 | In3 0.070 | 0.20 | In4 0.035 | 0.20 | B 0.035
Z, z = {}, 0.0
for nm, th, d in [("F.Cu", 0.035, 0.102), ("In1.Cu", 0.018, 0.20), ("In2.Cu", 0.070, 0.20), ("In3.Cu", 0.070, 0.20), ("In4.Cu", 0.035, 0.20), ("B.Cu", 0.035, 0)]:
    Z[nm] = z + th / 2; z += th + d
mm = P.ToMM

def poly_cells(pset, X, Y, mask):
    for i in range(pset.OutlineCount()):
        o = pset.Outline(i)
        pts = np.array([(mm(o.CPoint(k).x), mm(o.CPoint(k).y)) for k in range(o.PointCount())])
        if len(pts) < 3: continue
        inside = MPath(pts).contains_points(np.c_[X.ravel(), Y.ravel()]).reshape(X.shape)
        for h in range(pset.HoleCount(i)):
            ho = pset.Hole(i, h)
            hp = np.array([(mm(ho.CPoint(k).x), mm(ho.CPoint(k).y)) for k in range(ho.PointCount())])
            if len(hp) >= 3: inside &= ~MPath(hp).contains_points(np.c_[X.ravel(), Y.ravel()]).reshape(X.shape)
        mask |= inside

def extract(board, net, src_pads, sink_pads, bbox, h=0.05, sense_pads=None):
    x0, y0, x1, y1 = bbox
    xs = np.arange(x0, x1, h); ys = np.arange(y0, y1, h)
    X, Y = np.meshgrid(xs, ys); ny, nx = X.shape
    lid = {n: board.GetLayerID(n) for n in LAYERS}
    masks = {n: np.zeros((ny, nx), bool) for n in LAYERS}
    for zn in board.Zones():
        if zn.GetIsRuleArea() or zn.GetNetname() != net: continue
        for n in LAYERS:
            if zn.IsOnLayer(lid[n]): poly_cells(zn.GetFilledPolysList(lid[n]), X, Y, masks[n])
    for n in LAYERS:
        ps = P.SHAPE_POLY_SET()
        for t in board.GetTracks():
            if t.GetNetname() != net: continue
            if t.Type() == P.PCB_TRACE_T and t.GetLayer() == lid[n]:
                t.TransformShapeToPolygon(ps, lid[n], 0, P.FromMM(0.005), P.ERROR_INSIDE)
            elif t.Type() == P.PCB_VIA_T and t.IsOnLayer(lid[n]):
                t.TransformShapeToPolygon(ps, lid[n], 0, P.FromMM(0.005), P.ERROR_INSIDE)
        for fp in board.GetFootprints():
            for pd in fp.Pads():
                if pd.GetNetname() == net and pd.IsOnLayer(lid[n]):
                    pd.TransformShapeToPolygon(ps, lid[n], 0, P.FromMM(0.005), P.ERROR_INSIDE)
        ps.Simplify()
        poly_cells(ps, X, Y, masks[n])
    idx = {}
    nid = 0
    for n in LAYERS:
        a = -np.ones((ny, nx), int); k = masks[n].sum(); a[masks[n]] = np.arange(nid, nid + k); nid += k; idx[n] = a
    rows, cols, vals = [], [], []
    def link(a, b, g):
        rows.extend([a, b, a, b]); cols.extend([a, b, b, a]); vals.extend([g, g, -g, -g])
    for n in LAYERS:
        g = T[n] / RHO; a = idx[n]
        for sl_a, sl_b in [((slice(None), slice(0, -1)), (slice(None), slice(1, None))), ((slice(0, -1), slice(None)), (slice(1, None), slice(None)))]:
            A, B = a[sl_a], a[sl_b]; m = (A >= 0) & (B >= 0)
            for p_, q_ in zip(A[m], B[m]): link(p_, q_, g)
    cell = lambda x, y: (int(round((y - y0) / h)), int(round((x - x0) / h)))
    nvia = 0
    holes = []
    for t in board.GetTracks():
        if t.Type() == P.PCB_VIA_T and t.GetNetname() == net:
            v = P.Cast_to_PCB_VIA(t)
            holes.append((mm(v.GetPosition().x), mm(v.GetPosition().y), mm(v.GetDrillValue()), [n for n in LAYERS if v.IsOnLayer(lid[n])]))
    for fp in board.GetFootprints():
        for pd in fp.Pads():
            if pd.GetNetname() == net and pd.GetAttribute() == P.PAD_ATTRIB_PTH:
                holes.append((mm(pd.GetPosition().x), mm(pd.GetPosition().y), mm(pd.GetDrillSize().x), [n for n in LAYERS if pd.IsOnLayer(lid[n])]))
    for x, y, d, ls in holes:
        j, i = cell(x, y)
        if not (0 <= j < ny and 0 <= i < nx): continue
        area = math.pi / 4 * ((d + 2 * TP) ** 2 - d ** 2)
        ls = [n for n in LAYERS if n in ls and idx[n][j, i] >= 0]
        for la, lb in zip(ls, ls[1:]):
            link(idx[la][j, i], idx[lb][j, i], area / (RHO * abs(Z[lb] - Z[la])))
        nvia += 1
    def pad_nodes(pd, lay):
        ps = P.SHAPE_POLY_SET(); pd.TransformShapeToPolygon(ps, lid[lay], 0, P.FromMM(0.005), P.ERROR_INSIDE)
        m = np.zeros((ny, nx), bool); poly_cells(ps, X, Y, m)
        return [v for v in idx[lay][m] if v >= 0]
    def nodes_of(spec):
        out = set()
        for ref, num in spec:
            fp = board.FindFootprintByReference(ref)
            for pd in fp.Pads():
                if pd.GetNetname() == net and pd.GetAttribute() == P.PAD_ATTRIB_SMD and (num is None or pd.GetNumber() == num):
                    out |= set(pad_nodes(pd, "B.Cu" if fp.IsFlipped() else "F.Cu"))
        return out
    inj, snk = nodes_of(src_pads), nodes_of(sink_pads)
    sen = nodes_of(sense_pads) if sense_pads else inj
    assert inj and snk and sen, (net, len(inj), len(snk), len(sen))
    # super-node for the injection pad (pad metal = equipotential), 1 A injected; sink group at 0 V
    N = nid + 1; S = nid
    r2 = list(rows); c2 = list(cols); v2 = list(vals)
    for k in inj:
        r2 += [S, k, S, k]; c2 += [S, k, k, S]; v2 += [1e6, 1e6, -1e6, -1e6]
    Gm = sp.csr_matrix((v2, (r2, c2)), shape=(N, N))
    ncomp, lab = sp.csgraph.connected_components(Gm, directed=False)
    live = np.isin(lab, np.unique(lab[list(snk)]))
    assert live[S], "injection pad not connected to the sink through copper of " + net
    fixed = np.zeros(N, bool); fixed[list(snk)] = True
    free = live & ~fixed
    rhs = np.zeros(N); rhs[S] = 1.0
    V = np.zeros(N)
    V[free] = spl.spsolve(Gm[free][:, free].tocsc(), rhs[free])
    R = float(np.mean(V[list(sen)]))          # transfer resistance (sense pad voltage per ampere)
    R2t = float(V[S])                          # two-terminal resistance injection pad -> sink
    return dict(net=net, inject=src_pads, sink=sink_pads, sense=sense_pads or src_pads,
                R_mohm_20C=1e3 * R, R_mohm_60C=1e3 * R * (1 + 0.0039 * 40), R_two_terminal_mohm_20C=1e3 * R2t,
                vias_and_plated_holes=nvia, grid_mm=h, area_mm2={n: round(float(masks[n].sum() * h * h), 1) for n in LAYERS})

def u1_balls(board, net):
    return [("U1", pd.GetNumber()) for pd in board.FindFootprintByReference("U1").Pads() if pd.GetNetname() == net]

if __name__ == "__main__":
    b = P.LoadBoard(str(NP.PRJ / "kicad" / "pcb" / "radar65.kicad_pcb"))
    BB = (100.0, 100.0, 160.0, 150.0)
    h = float(sys.argv[1]) if len(sys.argv) > 1 else 0.05
    res = {}
    # LC-1 = VB2_1V0 copper from the Buck2 sense tap (R47 pad 2 = C22 node) to L5 pad 1, current entering at L3 pad 2,
    #      + VDD_1V0_RF copper L5 pad 2 -> U1 VDD_1V0_RF ball group (pdn.cir RPCB10: XL5 VB2_1V0 n10a; RPCB10 n10a VDD_1V0_RF)
    r1 = extract(b, "VB2_1V0", [("L3", "2")], [("L5", "1")], BB, h, sense_pads=[("R47", "2")])
    r2 = extract(b, "VDD_1V0_RF", [("L5", "2")], u1_balls(b, "VDD_1V0_RF"), BB, h)
    # LC-2 = VDD_1V2 copper, current entering at L2 pad 2, voltage at the FB_B1 tap (C21 pad 1, U2 pin 14 Kelvin), sink U1 1.2 V balls
    r3 = extract(b, "VDD_1V2", [("L2", "2")], u1_balls(b, "VDD_1V2"), BB, h, sense_pads=[("C21", "1")])
    res = {"LC-1_VB2_sense_to_L5": r1, "LC-1_VDD1V0RF_L5_to_U1": r2,
           "LC-1_total_mohm_20C": r1["R_mohm_20C"] + r2["R_mohm_20C"], "LC-1_total_mohm_60C": r1["R_mohm_60C"] + r2["R_mohm_60C"],
           "LC-1_limit_mohm": 0.5, "LC-2_VDD1V2_sense_to_U1": r3, "LC-2_limit_mohm": 1.0}
    json.dump(res, open(NP.PRJ / "kicad" / "reports" / "pdn_extraction.json", "w"), indent=1)
    print(json.dumps({k: (v if not isinstance(v, dict) else {kk: vv for kk, vv in v.items() if kk.startswith("R_")}) for k, v in res.items()}, indent=1))
