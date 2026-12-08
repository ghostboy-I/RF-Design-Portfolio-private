#!/usr/bin/env python3
"""chunk.py <set> <N>: run the next N not-yet-complete netlists of a gen11 set through one.py (sequential, foreground)."""
import sys, subprocess
from pathlib import Path
H = Path(__file__).parent
q = subprocess.run(["python3", str(H/("gen_s95.py" if sys.argv[1]=="s5" else "gen12.py"))] + ([] if sys.argv[1]=="s5" else [sys.argv[1]]), capture_output=True, text=True).stdout.split()
def ok(n):
    p = H/f"{n}.log"; return p.exists() and (lambda t: "Total elapsed" in t and "Simulation Failed" not in t)(p.read_bytes().decode("utf-8","replace").replace("\x00",""))
todo = [n for n in q if not ok(n)]
print(f"{sys.argv[1]}: {len(q)} total, {len(todo)} to do", flush=True)
if todo[:int(sys.argv[2])]: subprocess.run(["python3", str(H/"one.py")] + todo[:int(sys.argv[2])])
