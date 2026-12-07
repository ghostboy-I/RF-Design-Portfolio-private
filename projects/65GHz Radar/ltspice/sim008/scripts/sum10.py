#!/usr/bin/env python3
"""SIM_008 summary of SP81 / SP83 logs (.meas only)."""
import re, json, glob, sys
def meas(p):
    s = open(p, "rb").read().decode("utf-8", "replace").replace("\x00", ""); assert "Total elapsed" in s, p
    d = {}
    for ln in s.splitlines():
        m = re.match(r"^(\w+):.*=\s*([-\d.eE+]+)(?: FROM| AT|$)", ln) or re.match(r"^(\w+)=([-\d.eE+]+)", ln)
        if m: d[m.group(1).lower()] = float(m.group(2))
        m = re.match(r"^(\w+): .* AT ([-\d.eE+]+)", ln)
        if m: d[m.group(1).lower()] = float(m.group(2))
        if "FAIL" in ln.upper() and ":" not in ln[:3]: d.setdefault("_fail", []).append(ln.strip())
    d["_ver"] = s.splitlines()[0].strip(); return d
out = {}
for p in sorted(glob.glob("SP81_*.log")):
    m = re.match(r"SP81_Vb_KS([\dp]+)_TDG(\d+)_J(\d+)_SIM008", p); d = meas(p)
    out.setdefault("SP81", []).append(dict(name=p[:-4], KS=float(m.group(1).replace("p", ".")), TDG=int(m.group(2)), J=int(m.group(3)),
        asserted=d["tlo_nr"] > 1e-6, t_nr_fall_us=d.get("t_nr_fall", 0)*1e6 if d["tlo_nr"] > 1e-6 else None, nr_rerise=d.get("t_nr_rise", 0) > 1e-6,
        nr_low_in_window_us=d.get("tlo_nr", 0)*1e6, ng_max=d["ng_max"], db_min=d["db_min"], ok_low_us=d["tlo_ok"]*1e6, ok_low_all_us=d["tlo_ok_all"]*1e6,
        fb2_min=d["fb2_min"], fb2_lt0960_us=d["tlo_fb2_0960"]*1e6, fb2_lt0971_us=d["tlo_fb2_0971"]*1e6, v10_min=d["v10_min"], ver=d["_ver"]))
for p in [q for q in sorted(glob.glob("SP83_*.log")) if "Total elapsed" in open(q,"rb").read().decode("utf-8","replace").replace("\x00","")]:
    d = meas(p); out.setdefault("SP83", []).append(dict(name=p[:-4], **{k: v for k, v in d.items()}))
json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else "S81_SIM008_summary.json", "w"), indent=0)
r = out["SP81"]
for ks in sorted({x["KS"] for x in r}):
    for t in (4, 7, 10):
        s = [x for x in r if x["KS"] == ks and x["TDG"] == t]
        if not s: continue
        a = [x for x in s if x["asserted"]]
        print(f"KS {ks:g} TDG {t}: n={len(s)} asserted={len(a)} ok_low max {max(x['ok_low_us'] for x in s):.2f} min {min(x['ok_low_us'] for x in s):.2f} us; ng_max {max(x['ng_max'] for x in s):.3f}; "
              f"t_assert {min([x['t_nr_fall_us'] for x in a], default=0):.1f}-{max([x['t_nr_fall_us'] for x in a], default=0):.1f} us; fb2min {min(x['fb2_min'] for x in s):.5f}; okall-ok {max(x['ok_low_all_us']-x['ok_low_us'] for x in s):.3f}")
print({x["ver"] for x in r})
