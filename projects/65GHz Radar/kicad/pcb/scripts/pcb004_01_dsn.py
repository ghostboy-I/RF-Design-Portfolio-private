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
