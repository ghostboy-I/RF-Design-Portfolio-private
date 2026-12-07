#!/usr/bin/env python3
"""one.py <name...>: strictly sequential single LTspice runs (foreground). Log must contain 'Total elapsed'; a truncated log = crash -> one re-run.
SIM_009: all .raw deleted after the run (measurements are .meas only). Appends to queue.txt and crashes.txt."""
import sys, subprocess, time, shutil
from pathlib import Path
H = Path("/home/re3e/RF-Design-Portfolio/simscratch/sim009")
def ok(n):
    p = H / f"{n}.log"; return p.exists() and (lambda t: "Total elapsed" in t and "Simulation Failed" not in t)(p.read_bytes().decode("utf-8", "replace").replace("\x00", ""))
for n in sys.argv[1:]:
    if ok(n): continue
    assert shutil.disk_usage("/home").free > 3e9
    for att in (1, 2):
        for e in (".log", ".raw", ".op.raw"): (H / f"{n}{e}").unlink(missing_ok=True)
        ts = time.time()
        try: subprocess.run(["python3", "/home/re3e/RF-Design-Portfolio/tools/ltspice/run_simulation.py", str(H / f"{n}.cir")], capture_output=True, timeout=900)
        except subprocess.TimeoutExpired: subprocess.run(["pkill", "-f", "LTspice.exe.*" + n]); time.sleep(3)
        good = ok(n); line = f"{time.strftime('%H:%M:%S')} {n} att{att} {'OK' if good else 'CRASH/TRUNCATED'} {time.time()-ts:.0f}s"
        print(line, flush=True); open(H / "queue.txt", "a").write(line + "\n")
        if not good: open(H / "crashes.txt", "a").write(line + "\n")
        if good: break
        if (H / f"{n}.log").exists() and "Simulation Failed" in (H / f"{n}.log").read_bytes().decode("utf-8", "replace").replace("\x00", ""): break  # complete log, deterministic solver failure: no re-run
    for e in (".raw", ".op.raw"): (H / f"{n}{e}").unlink(missing_ok=True)
