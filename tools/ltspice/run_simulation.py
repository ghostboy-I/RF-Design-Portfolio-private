#!/usr/bin/env python3
"""Run a SPICE netlist in batch mode. Default simulator: LTspice (Windows build under Wine/muvm/FEX on this machine).
Usage: run_simulation.py <netlist.cir> [--out DIR] [--sim ltspice|ngspice]  -> writes <name>.log (+ .raw) and prints the log path.
Env overrides: LTSPICE_WINE (wine binary), LTSPICE_EXE (Windows path to LTspice.exe)."""
import argparse, os, shutil, subprocess, sys
from pathlib import Path

WINE = os.environ.get("LTSPICE_WINE", "/home/re3e/opt/wine/wine-11.23-amd64-wow64/bin/wine")
EXE = os.environ.get("LTSPICE_EXE", r"C:\Program Files\ADI\LTspice\LTspice.exe")

ap = argparse.ArgumentParser(); ap.add_argument("netlist"); ap.add_argument("--out")
ap.add_argument("--sim", choices=["ltspice", "ngspice"], default="ltspice")
a = ap.parse_args()
net = Path(a.netlist).resolve(); out = Path(a.out or net.parent).resolve(); out.mkdir(parents=True, exist_ok=True)
log = out / f"{net.stem}.log"

def read_log(p):  # LTspice may write UTF-8 or UTF-16LE
    b = p.read_bytes()
    if b[:2] == b"\xff\xfe" or (len(b) > 1 and b[1:2] == b"\x00"):
        return b.decode("utf-16-le", errors="replace").lstrip("\ufeff")
    return b.decode("utf-8", errors="replace")

if a.sim == "ltspice":
    sim = "LTspice"
    winpath = "Z:" + str(net).replace("/", "\\")
    cmd = ["muvm", "--", "FEXBash", "-c", f"'{WINE}' '{EXE}' -b '{winpath}'"]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
    src = net.with_suffix(".log")
    if not src.exists():
        print(f"simulator=LTspice exit={r.returncode} error=no log produced", file=sys.stderr); print(r.stderr[-2000:], file=sys.stderr); sys.exit(r.returncode or 1)
    text = read_log(src)
    log.write_text(text)
    for ext in (".raw", ".op.raw"):
        s = net.with_name(net.stem + ext)
        if s.exists() and out != net.parent: shutil.copy2(s, out / s.name)
    rc = r.returncode
else:
    sim = "ngspice"
    r = subprocess.run(["ngspice", "-b", str(net)], env=dict(os.environ, SPICE_COMPAT="lt"), capture_output=True, text=True, timeout=600)
    log.write_text(r.stdout + "\n" + r.stderr); rc = r.returncode

print(f"simulator={sim} exit={rc} log={log}")
if rc: print(r.stderr[-2000:], file=sys.stderr)
sys.exit(rc)
