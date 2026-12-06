#!/usr/bin/env python3
"""SIM_005 foreground batch runner: runb.py <budget_s> <queue files...>. Skips files whose .log already completed.
Stops before a file if elapsed + est > budget, or /home free < 3 GB. Per-file runner timeout 520 s (hung LTspice killed, logged VOID).
Post: AC lg -> lganal07; else delete .raw (KEEP set by name prefix for S1/rip/sw/S13_step/S4/zout which are analysed then deleted by caller)."""
import sys, os, time, subprocess, shutil
from pathlib import Path
H = Path(__file__).parent; os.chdir(H)
budget = float(sys.argv[1]); names = []
for q in sys.argv[2:]: names += (H / q).read_text().split() if q.startswith("queue_") else [q]
KEEP = ("S2_", "S3_", "S6_ripple", "S7rip", "S12_", "S13_step", "S4_", "S13_zout", "S8_zout", "S13_lg", "S8_lg")
t0 = time.time(); est = 20
ESTT = {}
fast = 0
TMO = int(os.environ.get('TMO', 260))
def done(n):
    p = H / f"{n}.log"
    if not p.exists(): return False
    t = p.read_text(errors="replace")
    return "Total elapsed" in t and ("Measurement" in t or ": MIN(" in t or ": MAX(" in t or ": AVG(" in t or n.startswith(("S13_lg", "S8_lg", "S4_", "S13_zout", "S8_zout")))
for n in names:
    if done(n): continue
    if (H / 'STOP').exists(): print('STOP file'); break
    ac = n.startswith(("S13_lg", "S8_lg", "S4_", "S13_zout", "S8_zout"))
    if time.time() - t0 + (est if ac else max(est, ESTT.get(n[:6], 150))) > budget: print("BUDGET stop before", n); break
    if shutil.disk_usage("/home").free < 3e9: print("STOP low disk before", n); break
    for e in (".log", ".raw", ".op.raw"): (H / f"{n}{e}").unlink(missing_ok=True)
    ts = time.time()
    try:
        r = subprocess.run(["python3", "/home/re3e/RF-Design-Portfolio/tools/ltspice/run_simulation.py", f"{n}.cir"], capture_output=True, text=True, timeout=(1500 if n.startswith(('S12_', 'S2_', 'S3_', 'S6_ripple', 'S7rip')) else TMO))
        out = r.stdout.strip()[-200:]
    except subprocess.TimeoutExpired:
        subprocess.run(["pkill", "-f", "LTspice.exe.*-b.*" + n]); time.sleep(5); out = "TIMEOUT"
        if (H / f"{n}.raw").exists(): (H / f"{n}.raw").rename(H / f"{n}.hung{int(time.time())}.raw")
    dt = time.time() - ts; est = dt + 5
    st = "OK" if done(n) else "FAIL-TO-RUN"
    if False and not n.startswith(("S13_lg", "S8_lg", "S4_", "S13_zout", "S8_zout")): st = "OK/no-meas"
    if st == "OK" and n.startswith("S4_") and (H / f"{n}.raw").exists():
        subprocess.run(f"python3 s4anal07.py {n}.raw", shell=True); (H / f"{n}.raw").unlink()
    if st == "OK" and n.startswith(("S13_lg", "S8_lg")) and (H / f"{n}.raw").exists():
        subprocess.run(f"python3 lganal07.py {n}.raw > {n}.lg.txt 2>&1", shell=True); (H / f"{n}.raw").unlink()
    if not n.startswith(KEEP) or st != "OK": (H / f"{n}.raw").unlink(missing_ok=True)
    (H / f"{n}.op.raw").unlink(missing_ok=True)
    fast = (fast + 1) if (st != "OK" and dt < 5) else 0
    line = f"{time.strftime('%H:%M:%S')} {n} {st} {dt:.0f}s {out}"
    print(line, flush=True); open(H / "queue.txt", "a").write(line + "\n")
    if fast >= 3: print("ABORT: 3 instant failures (simulator unavailable)"); break
print(f"batch end {time.time()-t0:.0f}s, free {shutil.disk_usage('/home').free/1e9:.1f} GB")
