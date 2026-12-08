#!/usr/bin/env python3
"""SIM_010 foreground driver: drive.py <set...>. Runs not-yet-complete netlists one at a time (one.py) and stops before a run whose
estimated duration would push this call past ~570 s (Bash foreground limit). Estimates: max observed per tag in queue.txt, else SIM_009 max."""
import sys, subprocess, time, re
from pathlib import Path
H = Path(__file__).parent; t0 = time.time()
EST = dict(S90=20, S91a=20, S91b=110, S91c=110, S91d=20, S91e=20, S92=300, S93=400, S94=350, S95=12, S96=260)
def tag(n): return n.split("_")[0]
def ok(n):
    p = H / f"{n}.log"; return p.exists() and (lambda t: "Total elapsed" in t and "Simulation Failed" not in t)(p.read_bytes().decode("utf-8", "replace").replace("\x00", ""))
def failed_twice(n):
    q = H / "queue.txt"; return q.exists() and sum(1 for l in q.read_text().splitlines() if l.split()[1:2] == [n]) >= 2
est = dict(EST)
if (H / "queue.txt").exists():
    obs = {}
    for l in (H / "queue.txt").read_text().splitlines():
        f = l.split(); tg = tag(f[1]) + ("CH" if "_CH1" in f[1] else ""); obs[tg] = max(obs.get(tg, 0), int(f[4][:-1]))
    est.update(obs)
for s in sys.argv[1:]:
    q = subprocess.run(["python3", str(H / ("gen_s95.py" if s == "s5" else "gen12.py"))] + ([] if s == "s5" else [s]), capture_output=True, text=True).stdout.split()
    todo = [n for n in q if not ok(n) and not failed_twice(n)]
    print(f"{s}: {len(q)} total, {len(todo)} to do", flush=True)
    for n in todo:
        e = est.get(tag(n) + ("CH" if "_CH1" in n else ""), est.get(tag(n), 400))
        if time.time() - t0 + e > float(__import__("os").environ.get("BUDGET", "570")): print("BUDGET STOP", flush=True); sys.exit(0)
        subprocess.run(["python3", str(H / "one.py"), n])
print("SETS DONE", flush=True)
