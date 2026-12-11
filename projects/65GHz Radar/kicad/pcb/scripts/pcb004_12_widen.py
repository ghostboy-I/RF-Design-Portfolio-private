"""PCB_004 step 12: restore the 0.15 mm signal width (config/pcb_standards.md) outside the U1 escape box.
Freerouting/A* used 0.10 mm (escape width) everywhere. Every track < 0.15 mm with no point inside U1_ESCAPE is widened
to 0.15; DRC then reverts any widened segment involved in a clearance/hole/short/edge violation; repeat. Remaining
0.10 mm segments outside the box are listed in reports/pcb004_widen.json (documented deviation)."""
import json, subprocess
from pcb003_common import *  # noqa
BOX = (116.6, 127.6, 127.4, 138.4)
BAD = {"clearance", "hole_clearance", "shorting_items", "tracks_crossing", "copper_edge_clearance"}
OUT = "/tmp/claude-1000/s/805633669552/scratchpad/drc_widen.json"
inb = lambda p: BOX[0] <= P.ToMM(p.x) <= BOX[2] and BOX[1] <= P.ToMM(p.y) <= BOX[3]
b = load(); wid = {}
for t in b.GetTracks():
    if t.Type() == P.PCB_TRACE_T and t.GetWidth() < mm(0.149) and not (inb(t.GetStart()) or inb(t.GetEnd())):
        wid[t.m_Uuid.AsString()] = t.GetWidth(); t.SetWidth(mm(0.15))
P.ZONE_FILLER(b).Fill(b.Zones()); save(b)
print("widened", len(wid))
reverted = set()
for it in range(8):
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--severity-error", "-o", OUT, str(PCB)], capture_output=True)
    bad = {i["uuid"] for v in json.load(open(OUT))["violations"] if v["type"] in BAD for i in v["items"]} & (set(wid) - reverted)
    if not bad:
        break
    b = load()
    for t in b.GetTracks():
        if t.m_Uuid.AsString() in bad:
            t.SetWidth(wid[t.m_Uuid.AsString()])
    reverted |= bad
    P.ZONE_FILLER(b).Fill(b.Zones()); save(b)
    print("pass", it, "reverted", len(bad))
b = load()
left = [(t.GetNetname(), round(P.ToMM(t.GetLength()), 3)) for t in b.GetTracks() if t.m_Uuid.AsString() in reverted]
json.dump(dict(widened=len(wid) - len(reverted), kept_010=len(reverted),
               kept_010_length_mm_by_net={n: round(sum(l for m_, l in left if m_ == n), 2) for n in sorted({n for n, _ in left})}),
          open(K / "reports" / "pcb004_widen.json", "w"), indent=1)
print("final widened", len(wid) - len(reverted), "kept 0.10:", len(reverted))
