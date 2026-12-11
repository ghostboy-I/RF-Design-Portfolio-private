#!/usr/bin/env python3
"""PCB_004 step 4b (copy of pcb003_05_prune.py for group pcb004:route): DRC gate for the auto-router output. Any net whose pcb003:route items take part in a clearance /
hole_clearance / shorting / crossing violation has ALL its pcb003:route items removed (it goes back to 'unconnected'
and is reported for manual routing). Loops until the router output is clearance-clean. Logs to reports/pcb004_prune_log.json."""
import json, os, subprocess
import pcbnew as P
from pcb003_common import PCB, K

OUT = "/tmp/claude-1000/s/805633669552/scratchpad/drc_prune.json"
BAD = {"clearance", "hole_clearance", "shorting_items", "tracks_crossing", "copper_edge_clearance", "hole_to_hole"}


def main():
    pruned = []
    for _ in range(10):
        b = P.LoadBoard(str(PCB))
        grp = [g for g in b.Groups() if g.GetName().startswith("pcb004:route")]
        if os.environ.get("PCB004_PRUNE_NEWEST") and grp:   # sequential mode: only the latest run may be removed
            grp = [max(grp, key=lambda g: g.GetName())]
        if not grp:
            break
        items = {str(i.m_Uuid.AsString()): (g, i) for g in grp for i in g.GetItems()}
        subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "-o", OUT, str(PCB)], capture_output=True)
        d = json.load(open(OUT))
        nets = set()
        for v in d["violations"]:
            if v["type"] in BAD:
                for it in v["items"]:
                    if it["uuid"] in items:
                        nets.add(items[it["uuid"]][1].GetNetname())
        if not nets:
            break
        for g, i in list(items.values()):
            if i.GetNetname() in nets:
                g.RemoveItem(i); b.Remove(i)
        pruned += sorted(nets)
        P.ZONE_FILLER(b).Fill(b.Zones())
        b.Save(str(PCB))
        print("pruned", sorted(nets))
    json.dump(dict(pruned_nets=pruned), open(K / "reports" / "pcb004_prune_log.json", "w"), indent=1)


if __name__ == "__main__":
    main()
