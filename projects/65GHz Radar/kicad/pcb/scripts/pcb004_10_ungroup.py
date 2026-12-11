"""PCB_004: remove one router output group (e.g. a detour that boxes in other pins), so nets can be re-ordered.
Usage: pcb004_10_ungroup.py GROUPNAME"""
import sys
from pcb003_common import *  # noqa
b = load(); clear_group(b, sys.argv[1]); P.ZONE_FILLER(b).Fill(b.Zones()); save(b)
open(K / "reports" / "pcb004_rip_local.log", "a").write(f"group {sys.argv[1]} removed\n"); print("removed group", sys.argv[1])
