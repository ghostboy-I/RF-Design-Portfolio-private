"""PCB_004 step 7: route nets one per run (so each sees the previous ones as obstacles), DRC prune after each.
Usage: [PCB004_FINE=1] pcb004_07_seq.py NET ..."""
import subprocess, sys
for n in sys.argv[1:]:
    r = subprocess.run([sys.executable, "pcb004_04_route.py", n], capture_output=True, text=True)
    res = [l for l in r.stdout.splitlines() if l.startswith(("ok", "FAIL")) or "FAIL" in l[:40]]
    p = subprocess.run([sys.executable, "pcb004_05_prune.py"], capture_output=True, text=True)
    pr = [l for l in p.stdout.splitlines() if "pruned" in l]
    print(n, "|", "; ".join(res), "|", pr or "clean", flush=True)
