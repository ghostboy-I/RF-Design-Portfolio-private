"""PCB_004 step 6: local rip-up of blocking low-current routing so blocked pads can escape.
Usage: pcb004_06_rip_local.py NET [x0 y0 x1 y1] ; removes F/L3/B track segments of NET (whole net or inside the window),
keeps vias on pads. Logged to reports/pcb004_rip_local.log."""
import sys
from pcb003_common import *  # noqa
net = sys.argv[1]
win = list(map(float, sys.argv[2:6])) if len(sys.argv) >= 6 else None
b = load(); m = P.ToMM
inw = lambda p: win is None or (win[0] <= m(p.x) <= win[2] and win[1] <= m(p.y) <= win[3])
rm = [t for t in b.GetTracks() if t.GetNetname() == net and t.Type() != P.PCB_VIA_T and (inw(t.GetStart()) or inw(t.GetEnd()))]
for t in rm:
    b.Remove(t)
P.ZONE_FILLER(b).Fill(b.Zones()); save(b)
open(K / "reports" / "pcb004_rip_local.log", "a").write(f"{net} {win} removed {len(rm)}\n")
print(net, "removed", len(rm))
