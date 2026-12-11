"""PCB_004 step 8: GND stitching for L6 pour pieces that carry a GND pad but no via (DRC 'unconnected' L2 vs L6 GND).
For each such piece, convert an F-L2 microvia inside it to a through via, else place one 0.40/0.20 through via (GND) at the interior point farthest from the piece edge
(>= 0.35 mm needed: via radius 0.20 + margin), avoiding other copper by DRC check afterwards."""
import sys
from pcb003_common import *  # noqa
out = sys.argv[1] if len(sys.argv) > 1 else None
b = load(); m = P.ToMM
P.ZONE_FILLER(b).Fill(b.Zones())
vias = [t for t in b.GetTracks() if t.GetNetname() == "GND" and t.Type() == P.PCB_VIA_T]
gnd = b.FindNet("GND")
added = []
R_VIA, R_HOLE = mm(0.20), mm(0.10)
others = [t for t in b.GetTracks() if t.GetNetname() != "GND"]
opads = [p for f in b.GetFootprints() for p in f.Pads() if p.GetNetname() != "GND"]
holes = [t for t in b.GetTracks() if t.Type() == P.PCB_VIA_T] + [p for f in b.GetFootprints() for p in f.Pads() if p.HasHole()]
CU = [P.F_Cu, P.In1_Cu, P.In2_Cu, P.In3_Cu, P.In4_Cu, P.B_Cu]


def ok_site(b, q):
    """Through via 0.40/0.20 at q: >= 0.15 mm to other-net copper on every layer (RF/PWR_HI safe), >= 0.20 mm hole-to-hole edge."""
    for h in holes:
        hd = h.GetDrill() if h.Type() == P.PCB_VIA_T else min(h.GetDrillSize().x, h.GetDrillSize().y)
        if (h.GetPosition() - q).EuclideanNorm() < R_HOLE + hd / 2 + mm(0.20):
            return False
    c = P.SHAPE_CIRCLE(q, R_VIA)
    for l in CU:
        for t in others:
            if t.IsOnLayer(l) and t.GetEffectiveShape(l).Collide(c, mm(0.15)):
                return False
        for p in opads:
            if p.IsOnLayer(l) and p.GetEffectiveShape(l).Collide(c, mm(0.15)):
                return False
        # other-net zone fills are not obstacles: the refill below clears around the via
    return True

for z in b.Zones():
    if z.GetZoneName() != "L6_GND_pour":
        continue
    ps = z.GetFilledPolysList(P.B_Cu)
    for i in range(ps.OutlineCount()):
        ch = ps.Outline(i)
        if not any(p.GetNetname() == "GND" and p.IsOnLayer(P.B_Cu) and ch.PointInside(p.GetPosition()) for f in b.GetFootprints() for p in f.Pads() if p.GetAttribute() == P.PAD_ATTRIB_SMD):
            continue   # only pieces that carry a bottom SMD GND pad (PTH pads already reach L2)
        if any(v.IsOnLayer(P.B_Cu) and ch.PointInside(v.GetPosition()) for v in vias):
            continue
        bb = ch.BBox(); cands = []
        for xi in range(bb.GetX(), bb.GetRight(), mm(0.025)):
            for yi in range(bb.GetY(), bb.GetBottom(), mm(0.025)):
                q = P.VECTOR2I(xi, yi)
                if ch.PointInside(q):
                    d = ch.SquaredDistance(q, True) ** 0.5
                    if d >= mm(0.30):
                        cands.append((d, q))
        best = None
        for d, q in sorted(cands, key=lambda c: -c[0]):
            if ok_site(b, q):
                best = (d, q); break
        if best is None:
            # fallback: via near the bottom GND pad of this piece + short B.Cu track (0.25 mm) pad -> via
            pad = [p for f in b.GetFootprints() for p in f.Pads() if p.GetNetname() == "GND" and p.IsOnLayer(P.B_Cu)
                   and p.GetAttribute() == P.PAD_ATTRIB_SMD and ch.PointInside(p.GetPosition())][0]
            pc = pad.GetPosition(); site = None
            for r in [x * 0.05 for x in range(4, 27)]:
                for k in range(72):
                    import math
                    q = P.VECTOR2I(pc.x + mm(r * math.cos(k * math.pi / 36)), pc.y + mm(r * math.sin(k * math.pi / 36)))
                    seg = P.SHAPE_SEGMENT(pc, q, mm(0.25))
                    if ok_site(b, q) and not any(o.IsOnLayer(P.B_Cu) and o.GetEffectiveShape(P.B_Cu).Collide(seg, mm(0.15))
                                                 for o in others + [p for p in opads]):
                        site = q; break
                if site: break
            if site is None:
                print("piece", i, "no legal via site", len(cands)); continue
            v = P.PCB_VIA(b); v.SetPosition(site); v.SetWidth(mm(0.40)); v.SetDrill(mm(0.20))
            v.SetLayerPair(P.F_Cu, P.B_Cu); v.SetNet(gnd); b.Add(v); added.append(v)
            t = P.PCB_TRACK(b); t.SetStart(pc); t.SetEnd(site); t.SetWidth(mm(0.25)); t.SetLayer(P.B_Cu); t.SetNet(gnd)
            b.Add(t); added.append(t)
            print("via", i, "near pad", pad.GetParentFootprint().GetReference(), m(site), "track", round(m((site - pc).EuclideanNorm()), 3))
            continue
        v = P.PCB_VIA(b); v.SetPosition(best[1]); v.SetWidth(mm(0.40)); v.SetDrill(mm(0.20))
        v.SetLayerPair(P.F_Cu, P.B_Cu); v.SetNet(gnd); b.Add(v); added.append(v)
        print("via", i, m(best[1]), "edge dist", round(m(best[0]), 3))
new = [v for v in added if v.GetParentGroup() is None]
if new:
    group(b, "pcb004:gnd_stitch", new)
P.ZONE_FILLER(b).Fill(b.Zones())
b.Save(out) if out else save(b)
