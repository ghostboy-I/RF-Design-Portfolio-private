#!/usr/bin/env python3
"""Compare the KiCad-exported schematic netlist with circuit_design/system_topology.net (NET INDEX)."""
import subprocess, re, sys, tempfile
import netparse as NP
sch = NP.PRJ / "kicad" / "project" / "radar65.kicad_sch"
out = tempfile.mktemp(suffix=".net")
subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadsexpr", "-o", out, str(sch)], check=True, capture_output=True)
txt = open(out).read()
kic = {}
for blk in re.split(r'\n\t\t\(net\n', txt.split("(nets", 1)[1])[1:]:
    nm = re.search(r'\(name "([^"]*)"\)', blk).group(1).split("/")[-1]
    nodes = re.findall(r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)', blk)
    if nm.startswith("unconnected-") or nm.startswith("Net-("): continue
    kic[nm] = sorted(f"{r}.{p}" for r, p in nodes)
if "<NO NET>" in kic: print("NO NET nodes:", kic["<NO NET>"])
comps, _ = NP.parse()
inv = {c["ref"]: {} for c in comps}
for r, mp in NP.PADMAP.items():
    for pin, pad in mp.items(): inv[r].setdefault(pad, []).append(pin)
ref_idx = NP.net_index(); ref_idx.pop("NC", None)
bad = 0
for n, nodes in ref_idx.items():
    exp = set(nodes)
    got = set()
    for x in kic.get(n, []):
        r, p = x.split(".", 1)
        for pin in inv.get(r, {}).get(p, [p]): got.add(f"{r}.{pin}")
    if exp != got:
        bad += 1; print("MISMATCH", n, "missing:", sorted(exp - got)[:8], "extra:", sorted(got - exp)[:8])
extra = set(kic) - set(ref_idx)
print(f"nets in topology: {len(ref_idx)}, in KiCad: {len(kic)}, mismatching: {bad}, KiCad-only nets: {sorted(extra)}")
sys.exit(1 if bad or extra else 0)
