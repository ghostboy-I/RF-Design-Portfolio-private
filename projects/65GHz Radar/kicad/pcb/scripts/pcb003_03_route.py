#!/usr/bin/env python3
"""PCB_003 step 3: grid A* router for the DRC 'unconnected items' (3 routing layers: F.Cu, L3 (In2), B.Cu).

Rules (config/pcb_standards.md + manufacturing/fabrication_notes.md 'BGA escape' process):
- outside the U1 escape box: track 0.15 mm, clearance 0.15 mm (pcb_standards 0.15/0.15)
- inside the U1 escape box: track 0.10 mm, clearance 0.10 mm (fab notes: clearance 0.10 BGA escape; DRC rule
  "U1 BGA escape" in radar65.kicad_dru)
- power nets wider (VDD_1V8_RF 0.4, VDD_3V3 0.3); never RF nets
- F.Cu never under U1 (escape is on L3 / B.Cu from the existing via-in-pad), never in antenna keep-outs, never in
  the GCPW corridors; no vias in/near antenna keep-outs or on SMD pads
- L3 is not used over the LC-1 VDD_1V0_RF / VB2 / VB3 pours (PDN extraction of PCB_002 stays valid)
- U1 GND balls are L1-L2 microvias, so they only block F.Cu / L2
Zones are not obstacles (they are refilled afterwards). Idempotent: removes group 'pcb003:route' first, then
routes whatever DRC still reports unconnected, puts the result into group 'pcb003:route'.
Usage: pcb003_03_route.py [net ...]   (optional net filter)"""
import json, math, re, subprocess, sys, heapq, time
import numpy as np
import pcbnew as P
from pcb003_common import PCB, K, clear_group, group

G = 0.025
X0, Y0, X1, Y1 = 100.0, 100.0, 160.0, 150.0
NX, NY = int(round((X1 - X0) / G)) + 1, int(round((Y1 - Y0) / G)) + 1
BGA = (116.6, 127.6, 127.4, 138.4)            # U1 escape box (ball field +0.6 mm)
W_IN, C_IN, W_OUT, C_OUT = 0.10, 0.10, 0.15, 0.18   # C_OUT = 0.15 + 0.03 grid-snapping margin; inside the box only orthogonal moves (exact)
VIA_D, VIA_DR = 0.40, 0.20
EDGE = 0.5
WIDE = {"VDD_1V8_RF": 0.4, "VDD_3V3": 0.3}
LAYS = ["F", "L3", "B"]
LID = {"F": P.F_Cu, "L3": P.In2_Cu, "B": P.B_Cu}
mm = P.ToMM
ci = lambda x: int(round((x - X0) / G))
cj = lambda y: int(round((y - Y0) / G))
GROUP = "pcb003:route"


def drc_unconnected(path):
    out = "/tmp/claude-1000/s/805633669552/scratchpad/drc_route.json"
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "-o", out, str(path)],
                   capture_output=True)
    return json.load(open(out))["unconnected_items"]


class Router:
    def __init__(self, b):
        self.b = b
        self.nets = {}
        self.pwr_ids = {self.nid(p.GetNetname()) for p in b.GetPads() if p.GetNetname() and p.GetNet().GetNetClassName() in ("PWR", "PWR_HI")}
        # copper owner maps per layer, rasterised with two inflations: [0] inside-BGA, [1] outside
        self.own = {k: [np.zeros((NY, NX), np.int32), np.zeros((NY, NX), np.int32)] for k in LAYS + ["I"]}   # "I": L2/L4/L5 copper (via obstacles only)
        self.novia = np.zeros((NY, NX), bool)
        self.holes = []
        self.inb = np.zeros((NY, NX), bool)
        self.inb[cj(BGA[1]):cj(BGA[3]) + 1, ci(BGA[0]):ci(BGA[2]) + 1] = True
        self.build()
        self.hm = self._holemap()

    def nid(self, n):
        if not n:
            return -1
        return self.nets.setdefault(n, len(self.nets) + 1)

    # ---------------------------------------------------------------- rasterisers (shape dilated by r)
    def _apply(self, k, sl, mask, o):
        for m in self.own[k]:
            pass
        raise NotImplementedError

    def mark(self, k, shape, o, hard=False):
        """shape: ('disc', x, y, r) | ('rect', x0, y0, x1, y1) | ('seg', xa, ya, xb, yb, r)"""
        for idx, infl in enumerate((C_IN, C_OUT)):
            g = self.own[k][idx]
            # extra half-width of the routed track is added in the free test via per-width dilation
            R = infl + (0.02 if o in self.pwr_ids else 0.0)     # PWR netclass clearance 0.12 (DRC applies it inside U1_ESCAPE too)
            if shape[0] == "disc":
                _, x, y, r = shape; xr = r + R
                x0, y0, x1, y1 = x - xr, y - xr, x + xr, y + xr
            elif shape[0] == "rect":
                _, x0, y0, x1, y1 = shape; x0 -= R; y0 -= R; x1 += R; y1 += R
            else:
                _, xa, ya, xb, yb, r = shape; xr = r + R
                x0, y0, x1, y1 = min(xa, xb) - xr, min(ya, yb) - xr, max(xa, xb) + xr, max(ya, yb) + xr
            i0, i1 = max(0, ci(x0) - 1), min(NX - 1, ci(x1) + 1)
            j0, j1 = max(0, cj(y0) - 1), min(NY - 1, cj(y1) + 1)
            if i0 > i1 or j0 > j1:
                continue
            xs = X0 + np.arange(i0, i1 + 1) * G
            ys = Y0 + np.arange(j0, j1 + 1) * G
            XX, YY = np.meshgrid(xs, ys)
            if shape[0] == "disc":
                m = np.hypot(XX - x, YY - y) <= xr
            elif shape[0] == "rect":
                m = (XX >= x0) & (XX <= x1) & (YY >= y0) & (YY <= y1)
            else:
                dx, dy = xb - xa, yb - ya; L2 = dx * dx + dy * dy
                t = np.clip(((XX - xa) * dx + (YY - ya) * dy) / L2, 0, 1) if L2 > 0 else 0
                m = np.hypot(XX - (xa + t * dx), YY - (ya + t * dy)) <= xr
            sub = g[j0:j1 + 1, i0:i1 + 1]
            if hard or o == -1:
                sub[m] = -1
            else:
                sub[m & (sub != 0) & (sub != o)] = -1
                sub[m & (sub == 0)] = o

    def build(self):
        b = self.b
        for fp in b.GetFootprints():
            for pd in fp.Pads():
                o = self.nid(pd.GetNetname())
                pos = pd.GetPosition(); x, y = mm(pos.x), mm(pos.y)
                bb = pd.GetBoundingBox()
                circ = pd.GetShape(P.F_Cu) == P.PAD_SHAPE_CIRCLE
                th = pd.GetAttribute() in (P.PAD_ATTRIB_PTH, P.PAD_ATTRIB_NPTH)
                if th:
                    self.holes.append((x, y, mm(pd.GetDrillSize().x) / 2))
                for k in LAYS:
                    if th or pd.IsOnLayer(LID[k]):
                        if circ:
                            self.mark(k, ("disc", x, y, mm(pd.GetSize(P.F_Cu).x) / 2), o)
                        else:
                            self.mark(k, ("rect", mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())), o)
                        if th and k == "L3" and not pd.IsOnLayer(LID[k]):
                            self.mark(k, ("disc", x, y, mm(pd.GetDrillSize().x) / 2 + 0.05), o)
                if pd.GetAttribute() == P.PAD_ATTRIB_SMD:
                    r = VIA_D / 2 + 0.05
                    self.novia[max(0, cj(mm(bb.GetTop()) - r)):cj(mm(bb.GetBottom()) + r) + 1,
                               max(0, ci(mm(bb.GetLeft()) - r)):ci(mm(bb.GetRight()) + r) + 1] = True
        for t in b.GetTracks():
            o = self.nid(t.GetNetname())
            if t.GetClass() == "PCB_VIA":
                v = t; x, y = mm(v.GetPosition().x), mm(v.GetPosition().y); r = mm(v.GetWidth(P.F_Cu)) / 2
                lays = ["F", "I"] if v.GetViaType() == P.VIATYPE_MICROVIA else LAYS + ["I"]
                for k in lays:
                    self.mark(k, ("disc", x, y, r), o)
                if v.GetViaType() != P.VIATYPE_MICROVIA:
                    self.holes.append((x, y, mm(v.GetDrill()) / 2))
                else:
                    self.holes.append((x, y, mm(v.GetDrill()) / 2))
                continue
            if t.GetLayer() in (P.In1_Cu, P.In3_Cu, P.In4_Cu):
                self.mark("I", ("seg", mm(t.GetStart().x), mm(t.GetStart().y), mm(t.GetEnd().x), mm(t.GetEnd().y),
                                mm(t.GetWidth()) / 2), o)
            for k in LAYS:
                if t.GetLayer() == LID[k]:
                    self.mark(k, ("seg", mm(t.GetStart().x), mm(t.GetStart().y), mm(t.GetEnd().x), mm(t.GetEnd().y),
                                  mm(t.GetWidth()) / 2), o)
        # keep-outs / reserved
        for z in b.Zones():
            if z.GetIsRuleArea() and z.GetZoneName() != "U1_ESCAPE":
                bb = z.GetBoundingBox()
                x0, y0, x1, y1 = mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())
                for k in LAYS:
                    if z.GetLayerSet().Contains(LID[k]) and (k == "F" or z.GetDoNotAllowTracks()):
                        self.mark(k, ("rect", x0, y0, x1, y1), -1, hard=True)
                self.novia[max(0, cj(y0 - 0.5)):cj(y1 + 0.5) + 1, max(0, ci(x0 - 0.5)):ci(x1 + 0.5) + 1] = True
        log = json.load(open(K / "reports" / "pcb_build_log.json"))
        for n, pts in log["rf_paths"].items():
            for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                self.mark("F", ("seg", xa, ya, xb, yb, 1.1), -1, hard=True)
                for xx, yy in ((xa, ya), (xb, yb)):
                    pass
            for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
                n_ = max(1, int(math.dist((xa, ya), (xb, yb)) / 0.2))
                for s in range(n_ + 1):
                    x = xa + (xb - xa) * s / n_; y = ya + (yb - ya) * s / n_
                    self.novia[max(0, cj(y - 1.0)):cj(y + 1.0) + 1, max(0, ci(x - 1.0)):ci(x + 1.0) + 1] = True
        self.mark("F", ("rect", 116.5, 127.5, 127.5, 138.5), -1, hard=True)       # no L1 copper under U1
        # L3 power pours that carry the LC-1 / LC-2 paths (VDD_1V0_RF, VB2_1V0, VB3_1V8) and the VIN_5V pour
        for z in b.Zones():
            if (not z.GetIsRuleArea()) and z.GetLayerSet().Contains(P.In2_Cu) and z.GetNetname() in (
                    "VDD_1V0_RF", "VB2_1V0", "VB3_1V8", "VIN_OR"):
                bb = z.GetBoundingBox()
                self.mark("L3", ("rect", mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())), -1, hard=True)
        for k in LAYS:
            for g in self.own[k]:
                e = int(EDGE / G) + 1
                g[:, :e] = -1; g[:, -e:] = -1; g[:e, :] = -1; g[-e:, :] = -1
        self.novia[:, :int(1.0 / G)] = True; self.novia[:, -int(1.0 / G):] = True
        self.novia[:int(1.0 / G), :] = True; self.novia[-int(1.0 / G):, :] = True

    # ---------------------------------------------------------------- free tests
    def _free(self, k, i, j, o, w):
        """centre-line cell free for a track of width w (own copper allowed)."""
        idx = 0 if self.inb[j, i] else 1
        g = self.own[k][idx]
        hw = (W_IN if idx == 0 else w) / 2
        r = int(math.ceil(hw / G))
        if r == 0:
            v = g[j, i]; return v == 0 or v == o
        sub = g[max(0, j - r):j + r + 1, max(0, i - r):i + r + 1]
        return bool(np.all((sub == 0) | (sub == o)))

    def via_ok(self, i, j, o):
        if self.novia[j, i] or self.inb[j, i]:
            return False
        x, y = X0 + i * G, Y0 + j * G
        for hx, hy, hr in self.holes:
            if abs(hx - x) < 1.2 and abs(hy - y) < 1.2 and math.dist((hx, hy), (x, y)) < hr + VIA_DR / 2 + 0.25:
                return False
        r = int(math.ceil(VIA_D / 2 / G))
        for k in LAYS:
            g = self.own[k][1]
            sub = g[max(0, j - r):j + r + 1, max(0, i - r):i + r + 1]
            if not np.all((sub == 0) | (sub == o)):
                return False
        return True

    # ---------------------------------------------------------------- A* (windowed, precomputed free maps)
    def _holemap(self):
        hm = np.zeros((NY, NX), bool)
        for hx, hy, hr in self.holes:
            R = hr + VIA_DR / 2 + 0.25
            i0, i1 = max(0, ci(hx - R)), min(NX - 1, ci(hx + R)); j0, j1 = max(0, cj(hy - R)), min(NY - 1, cj(hy + R))
            XX, YY = np.meshgrid(X0 + np.arange(i0, i1 + 1) * G, Y0 + np.arange(j0, j1 + 1) * G)
            hm[j0:j1 + 1, i0:i1 + 1] |= np.hypot(XX - hx, YY - hy) < R
        return hm

    @staticmethod
    def _disk(r):
        n = int(math.ceil(r / G))
        yy, xx = np.mgrid[-n:n + 1, -n:n + 1]
        return (np.hypot(xx, yy) * G) <= r + 1e-9

    def route(self, n, pa, la, pb, lb, w, margin=9.0, budget=3_000_000):
        from scipy.ndimage import binary_dilation as dil
        o = self.nid(n)
        ex = 0.02 if o in self.pwr_ids else 0.0
        wx0, wx1 = max(X0, min(pa[0], pb[0]) - margin), min(X1, max(pa[0], pb[0]) + margin)
        wy0, wy1 = max(Y0, min(pa[1], pb[1]) - margin), min(Y1, max(pa[1], pb[1]) + margin)
        i0, i1, j0, j1 = ci(wx0), ci(wx1), cj(wy0), cj(wy1)
        sl = (slice(j0, j1 + 1), slice(i0, i1 + 1))
        inb = self.inb[sl]
        free, viab = {}, self.novia[sl] | inb | self.hm[sl]
        for k in LAYS:
            fin = self.own[k][0][sl]; fout = self.own[k][1][sl]
            bi = dil((fin != 0) & (fin != o), self._disk(W_IN / 2 + ex))
            bo = dil((fout != 0) & (fout != o), self._disk(w / 2 + ex))
            free[k] = np.where(inb, ~bi, ~bo)
            viab |= dil((fout != 0) & (fout != o), self._disk(VIA_D / 2))
        fI = self.own["I"][1][sl]
        viab |= dil((fI != 0) & (fI != o), self._disk(VIA_D / 2))
        H, Wd = j1 - j0 + 1, i1 - i0 + 1
        si, sj, ti, tj = ci(pa[0]) - i0, cj(pa[1]) - j0, ci(pb[0]) - i0, cj(pb[1]) - j0
        for k in LAYS:      # own pad / via copper near the end points is always enterable
            for (x_, y_) in ((si, sj), (ti, tj)):
                r = 2      # was 16: allowed own-inflated cells too close to neighbours (PCB_003 clearance fix)
                sub = self.own[k][0][j0 + max(0, y_ - r):j0 + y_ + r + 1, i0 + max(0, x_ - r):i0 + x_ + r + 1]
                free[k][max(0, y_ - r):y_ + r + 1, max(0, x_ - r):x_ + r + 1] |= (sub == o)
        starts = [(k, si, sj) for k in la]
        goals = {(k, ti, tj) for k in lb}
        hf = lambda i, j: 1.2 * math.hypot(i - ti, j - tj)
        nb = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0),
              (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
        lcost = {"F": 1.3, "L3": 1.15, "B": 1.0}
        openq = [(hf(si, sj), 0.0, s, None) for s in starts]
        came, cost = {}, {s: 0.0 for s in starts}
        it = 0; s = None
        sset = set(starts)
        while openq:
            f, c, s, par = heapq.heappop(openq)
            if s in came:
                continue
            came[s] = par; it += 1
            if s in goals or it > budget:
                break
            k, i, j = s
            fk = free[k]
            for di, dj, dc in nb:
                ii, jj = i + di, j + dj
                if not (0 <= ii < Wd and 0 <= jj < H) or not fk[jj, ii]:
                    continue
                if di and dj and (inb[j, i] or inb[jj, ii]):
                    continue
                t = (k, ii, jj)
                if t in came:
                    continue
                nc = c + dc * lcost[k]
                if nc < cost.get(t, 1e18):
                    cost[t] = nc; heapq.heappush(openq, (nc + hf(ii, jj), nc, t, s))
            through_start = s in sset and len(sset) > 1
            if through_start or not viab[j, i]:
                for ko in LAYS:
                    if ko == k:
                        continue
                    t = (ko, i, j)
                    if t in came or not free[ko][j, i]:
                        continue
                    nc = c if (through_start and t in sset) else c + 40
                    if nc < cost.get(t, 1e18):
                        cost[t] = nc; heapq.heappush(openq, (nc + hf(i, j), nc, t, s))
        if s not in goals:
            return None, it
        path = []
        while s is not None:
            path.append((s[0], s[1] + i0, s[2] + j0)); s = came[s]
        return path[::-1], it

    def commit(self, n, path, w, pa, pb, start_thru):
        b = self.b; o = self.nid(n); net = b.FindNet(n)
        items = []
        # split into same-layer runs
        runs, cur = [], [path[0]]
        vias = []
        for a, c in zip(path, path[1:]):
            if a[0] != c[0]:
                if not (a in [(k, path[0][1], path[0][2]) for k in LAYS] and start_thru) and \
                        not (a[1] == path[-1][1] and a[2] == path[-1][2]):
                    vias.append((a[1], a[2]))
                runs.append(cur); cur = [c]; continue
            cur.append(c)
        runs.append(cur)
        for ri, run in enumerate(runs):
            if len(run) < 2 and not (ri == 0 or ri == len(runs) - 1):
                continue
            k = run[0][0]
            pts = [(X0 + q[1] * G, Y0 + q[2] * G, self.inb[q[2], q[1]]) for q in run]
            # compress collinear points (keep width-class boundaries)
            comp = [pts[0]]
            for idx in range(1, len(pts) - 1):
                a, m, c = comp[-1], pts[idx], pts[idx + 1]
                cross = (m[0] - a[0]) * (c[1] - m[1]) - (m[1] - a[1]) * (c[0] - m[0])
                if abs(cross) > 1e-9 or m[2] != a[2] or c[2] != m[2]:
                    comp.append(m)
            comp.append(pts[-1])
            xy = [(p[0], p[1], p[2]) for p in comp]
            if ri == 0:
                xy.insert(0, (pa[0], pa[1], xy[0][2]))
            if ri == len(runs) - 1:
                xy.append((pb[0], pb[1], xy[-1][2]))
            for (ax, ay, ain), (cx, cy, cin) in zip(xy, xy[1:]):
                if abs(ax - cx) < 1e-6 and abs(ay - cy) < 1e-6:
                    continue
                ww = W_IN if (ain or cin) else w
                t = P.PCB_TRACK(b)
                t.SetStart(P.VECTOR2I(P.FromMM(ax), P.FromMM(ay))); t.SetEnd(P.VECTOR2I(P.FromMM(cx), P.FromMM(cy)))
                t.SetWidth(P.FromMM(ww)); t.SetLayer(LID[k]); t.SetNet(net); b.Add(t); items.append(t)
                self.mark(k, ("seg", ax, ay, cx, cy, ww / 2), o)
        for i, j in vias:
            x, y = X0 + i * G, Y0 + j * G
            v = P.PCB_VIA(b); v.SetPosition(P.VECTOR2I(P.FromMM(x), P.FromMM(y))); v.SetNet(net)
            v.SetViaType(P.VIATYPE_THROUGH); v.SetLayerPair(P.F_Cu, P.B_Cu)
            v.SetWidth(P.FromMM(VIA_D)); v.SetDrill(P.FromMM(VIA_DR)); b.Add(v); items.append(v)
            for k in LAYS + ["I"]:
                self.mark(k, ("disc", x, y, VIA_D / 2), o)
            self.holes.append((x, y, VIA_DR / 2))
        if vias:
            self.hm = self._holemap()
        return items


def item_layers(b, desc, pos, n):
    """layers a DRC item can be reached on + whether it is a through item at that point"""
    x, y = pos
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA" and t.GetNetname() == n and t.GetViaType() != P.VIATYPE_MICROVIA:
            if math.dist((mm(t.GetPosition().x), mm(t.GetPosition().y)), (x, y)) < 0.2:
                return LAYS, True, (mm(t.GetPosition().x), mm(t.GetPosition().y))
    if "PTH" in desc or "F.Cu - B.Cu" in desc:
        return LAYS, True, pos
    for k, nm in (("F", "on F.Cu"), ("B", "on B.Cu"), ("L3", "on L3_SIG_PWR")):
        if nm in desc:
            return [k], False, pos
    return None, False, pos


def main():
    flt = set(sys.argv[1:])
    b = P.LoadBoard(str(PCB))
    clear_group(b, GROUP)
    P.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(str(PCB))
    unc = drc_unconnected(PCB)
    t0 = time.time()
    R = Router(b)
    print(f"grid built {time.time() - t0:.1f}s")
    pairs = []
    for u in unc:
        a, c = u["items"]
        if a["description"].startswith("Zone") or c["description"].startswith("Zone"):
            continue
        n = re.search(r"\[([^\]]+)\]", a["description"]).group(1)
        if n.startswith("RF_") or (flt and n not in flt):
            continue
        pa, pc = (a["pos"]["x"], a["pos"]["y"]), (c["pos"]["x"], c["pos"]["y"])
        la, ta, pa = item_layers(b, a["description"], pa, n)
        lc, tc, pc = item_layers(b, c["description"], pc, n)
        if not la or not lc:
            print("skip (layer)", n, a["description"], c["description"]); continue
        pairs.append((math.dist(pa, pc), n, pa, la, ta, pc, lc))
    done, failed, new = [], [], []
    seen = set()
    for d, n, pa, la, ta, pc, lc in sorted(pairs, key=lambda p: (0 if p[2][0] < 128 and abs(p[2][1] - 133) < 6 else 1, p[0])):
        key = (n, round(pa[0], 2), round(pa[1], 2))
        w = WIDE.get(n, W_OUT)
        t1 = time.time()
        path, it = R.route(n, pa, la, pc, lc, w)
        if path is None:
            path, it = R.route(n, pa, la, pc, lc, w, margin=25.0)
        if path is None and w > W_OUT:
            w = W_OUT; path, it = R.route(n, pa, la, pc, lc, w)
        if path is None:
            failed.append((n, pa, pc)); print(f"FAIL {n} {pa}->{pc} it={it} {time.time() - t1:.1f}s"); continue
        new += R.commit(n, path, w, pa, pc, ta)
        done.append(n); print(f"ok   {n} {pa}->{pc} it={it} {time.time() - t1:.1f}s")
    if new:
        group(b, GROUP, new)
    P.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(str(PCB))
    json.dump(dict(routed=done, failed=failed), open(K / "reports" / "pcb003_route_log.json", "w"), indent=1)
    print("routed", len(done), "failed", len(failed))


if __name__ == "__main__":
    main()
