#!/usr/bin/env python3
"""one.py <name...>: strictly sequential single LTspice runs (foreground). Log must contain 'Total elapsed'; a truncated log = crash -> one re-run.
Raw: S63/S64 extracted then deleted; others deleted. Appends to queue.txt and crashes.txt."""
import sys, subprocess, time, shutil
from pathlib import Path
H = Path("/home/re3e/RF-Design-Portfolio/simscratch/sim008")
def ok(n):
    p = H / f"{n}.log"; return p.exists() and "Total elapsed" in p.read_bytes().decode("utf-8", "replace").replace("\x00", "")
for n in sys.argv[1:]:
    if ok(n): continue
    assert shutil.disk_usage("/home").free > 3e9
    for att in (1, 2):
        for e in (".log", ".raw", ".op.raw"): (H / f"{n}{e}").unlink(missing_ok=True)
        ts = time.time()
        try: subprocess.run(["python3", "/home/re3e/RF-Design-Portfolio/tools/ltspice/run_simulation.py", str(H / f"{n}.cir")], capture_output=True, timeout=300)
        except subprocess.TimeoutExpired: subprocess.run(["pkill", "-f", "LTspice.exe.*" + n]); time.sleep(3)
        good = ok(n); line = f"{time.strftime('%H:%M:%S')} {n} att{att} {'OK' if good else 'CRASH/TRUNCATED'} {time.time()-ts:.0f}s"
        print(line, flush=True); open(H / "queue.txt", "a").write(line + "\n")
        if not good: open(H / "crashes.txt", "a").write(line + "\n")
        if good: break
    r = H / f"{n}.raw"
    if good and r.exists():
        if n.startswith("SP73"): subprocess.run(["python3", str(H / "s63anal.py"), str(r)], cwd=H, capture_output=True)
        if n.startswith("SP72"): subprocess.run(["python3", str(H / "lg1.py"), str(r)], cwd=H, capture_output=True)
        if n.startswith("SP75"): subprocess.run(["python3", str(H / "z1.py"), str(r)], cwd=H, capture_output=True)
        if n.startswith("S74"): subprocess.run(f"python3 rawfft.py {r} --json {n}.fft.json --png {n}.png > {n}.fft.txt; python3 rip08.py {r} > /dev/null", shell=True, cwd=H)
    for e in (".raw", ".op.raw"): (H / f"{n}{e}").unlink(missing_ok=True)
