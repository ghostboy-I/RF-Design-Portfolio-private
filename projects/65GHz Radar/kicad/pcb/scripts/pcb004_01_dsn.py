"""PCB_004 step 1: lock every existing track/via (RF, power and PCB_003 routing stay fixed), export Specctra DSN."""
from pcb003_common import *  # noqa
b = load()
n = 0
for t in b.GetTracks():
    if not t.IsLocked():
        t.SetLocked(True); n += 1
save(b)
out = PCB.parent / "freerouting" / "radar65.dsn"
ok = P.ExportSpecctraDSN(b, str(out))
print("locked", n, "dsn", ok, out)

# Routing-only rule override (DSN text, the board netclasses are unchanged). U1 is 0.65 mm pitch with
# 0.35 mm via-in-pad lands: 0.30 mm gap, so an escape needs <= 0.10 track + 2 x 0.10 clearance.
# Freerouting has no area rules, so: Default width 0.10, PWR width 0.20 / clearance 0.12 (unchanged).
# KiCad DRC (PWR 0.12 outside U1_ESCAPE) is still the authority; violators are pruned by pcb004_03.
import re
t = out.read_text()
def cls(name, w, c):
    global t
    i = t.index("(class %s " % name)
    j = t.index("(width", i); k = t.index(")", t.index("(clearance", j)) + 1
    t = t[:j] + "(width %d)\n        (clearance %d)" % (w, c) + t[k:]
cls("kicad_default", 100, 100)
cls("PWR", 200, 120)
out.write_text(t)
print(re.findall(r"\(class ([\w,]+)(?:[^(]|\([^c])*?\(circuit[^)]*\)\s*\)\s*\(rule\s*\(width (\d+)\)\s*\(clearance (\d+)\)", t, flags=re.S))
