#!/usr/bin/env python3
"""SIM_006 foreground batch runner (from SIM_005 runb.py): runb08.py <budget_s> <queue files or names...>.
Skips completed logs; stops on budget or /home free < 3 GB; per-file timeout TMO (hung LTspice killed, logged). AC loop-gain raws -> lganal08 then deleted;
zout/ripple/start-up raws kept for the caller's extraction (deleted afterwards); all other raws deleted."""
import sys, os, time, subprocess, shutil
from pathlib import Path
H = Path(__file__).parent; os.chdir(H)
budget = float(sys.argv[1]); names = []
for q in sys.argv[2:]: names += (H / q).read_text().split() if q.startswith("queue_") else [q]
KEEP = ("S65_zout", "S64_rip", "S63_")
TMO = int(os.environ.get("TMO", 520)); t0 = time.time(); est = 30
def done(n):
    p = H / f"{n}.log"
    if not p.exists(): return False
    t = p.read_bytes().decode("utf-8", "replace") if True else ""
    if "\x00" in t: t = p.read_bytes().decode("utf-16-le", "replace")
    return "Total elapsed" in t and (n.startswith(("S62_lg", "S65_zout")) or "Measurement" in t or ": MIN(" in t or ": MAX(" in t or "=" in t.split("Total elapsed")[0][-4000:])
for n in names:
    if done(n): continue
    if time.time() - t0 + est > budget: print("BUDGET stop before", n); break
    if shutil.disk_usage("/home").free < 3e9: print("STOP low disk before", n); break
    for e in (".log", ".raw", ".op.raw"): (H / f"{n}{e}").unlink(missing_ok=True)
    ts = time.time()
    try:
        r = subprocess.run(["python3", "/home/re3e/RF-Design-Portfolio/tools/ltspice/run_simulation.py", f"{n}.cir"], capture_output=True, text=True, timeout=TMO)
        out = r.stdout.strip()[-120:]
    except subprocess.TimeoutExpired:
        subprocess.run(["pkill", "-f", "LTspice.exe.*-b.*" + n]); time.sleep(5); out = "TIMEOUT"
    dt = time.time() - ts; est = max(30, dt + 5)
    st = "OK" if done(n) else "FAIL-TO-RUN"
    if st == "OK" and n.startswith("S62_lg") and (H / f"{n}.raw").exists():
        subprocess.run(f"python3 lganal08.py {n}.raw > {n}.lg.txt 2>&1", shell=True)
    if not n.startswith(KEEP) or st != "OK": (H / f"{n}.raw").unlink(missing_ok=True)
    (H / f"{n}.op.raw").unlink(missing_ok=True)
    line = f"{time.strftime('%H:%M:%S')} {n} {st} {dt:.0f}s {out}"
    print(line, flush=True); open(H / "queue.txt", "a").write(line + "\n")
print(f"batch end {time.time()-t0:.0f}s, free {shutil.disk_usage('/home').free/1e9:.1f} GB")
