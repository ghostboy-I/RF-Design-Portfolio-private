import json, glob, sys, re
for ks in sys.argv[1:]:
    rows = []
    for p in sorted(glob.glob(f"S13_lg_KS{ks}_c*_SIM005_margins.json")): rows += json.load(open(p))
    print(f"KS{ks}: {len(rows)} cases")
    for b in ("B1", "B2", "B3"):
        pm = [(r[b]["PM"], r["step"]) for r in rows if r[b]["PM"] is not None]; gm = min(r[b]["GM"] for r in rows)
        fc = [r[b]["fc"] for r in rows if r[b]["fc"]]; nopm = sum(1 for r in rows if r[b]["PM"] is None)
        print(f"  {b}: PM {min(pm)[0]:.1f}-{max(pm)[0]:.1f} deg (worst {min(pm)[1]}), <45: {sum(1 for x,_ in pm if x<45)}, GM min {gm}, fc {min(fc)/1e3:.1f}-{max(fc)/1e3:.1f} kHz, no-crossing {nopm}")
