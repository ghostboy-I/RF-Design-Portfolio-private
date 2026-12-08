#!/usr/bin/env python3
"""SIM_010: tables (markdown) from S9_SIM010_summary.json. Run sum11.py first. Times in ms."""
import json, re, collections
from pathlib import Path
H = Path(__file__).parent
D = json.load(open(H / "S9_SIM010_summary.json"))
def g(d, k): return d.get(k)
def ms(x, off=0.0): return "-" if x is None else f"{(x - off) * 1e3:.3f}"
def grp(prefix):
    return {k: v for k, v in D.items() if k.startswith(prefix)}
out = []
def P(s=""): out.append(s)
# ---- S9-0
P("### S9-0 regression (SUPV 0)")
P("| Run | NR_MIN V | TNR_FALL (0.65 V) ms | FB_B2_S min V | OK low us |"); P("|---|---|---|---|---|")
for k, v in grp("S90_").items():
    P(f"| {k} | {v.get('nr_min', 0):.4f} | {ms(g(v, 'tnr_fall'))} | {v.get('fb2_min', 0):.9f} | {v.get('tlo_ok', 0)*1e6:.2f} |")
# ---- S9-1 burst
for tag, title in (("S91a", "S9-1a KS 1, 64 corners, Kimm, TDG 4u, 1.5 ms"), ("S91d", "S9-1d KS 10, 8 worst corners, Kimm"), ("S91e", "S9-1e KS 1, 8 worst corners, Ktyp / Kslow")):
    P(); P(f"### {title}")
    P("| Variant | Corner | n | failed | NRESET asserted (count) | NR_MIN worst V | PMIC_PGOOD asserted (count) | TPG_FALL min-max ms | PG low in window max ms |"); P("|---|---|---|---|---|---|---|---|---|")
    G = collections.defaultdict(list)
    for k, v in grp(tag + "_").items():
        m = re.match(rf"{tag}_(S\d\w*?)_(K\w+?)_KS", k); G[(m.group(1), m.group(2))].append(v)
    for (sv, kc), L in sorted(G.items()):
        ok = [v for v in L if not v.get("_failed")]
        nra = sum(1 for v in ok if v.get("nr_min", 9) < 1.57); pga = [v for v in ok if v.get("pg_min", 9) < 0.8]
        tf = [v["tpg_fall"] for v in pga if v.get("tpg_fall")]
        P(f"| {sv} | {kc} | {len(L)} | {len(L)-len(ok)} | {nra} | {min(v['nr_min'] for v in ok):.4f} | {len(pga)} | "
          f"{(min(tf)*1e3 if tf else 0):.3f}-{(max(tf)*1e3 if tf else 0):.3f} | {max((v.get('tlo_pg', 0) for v in ok), default=0)*1e3:.3f} |")
for tag, title in (("S91b", "S9-1b S1 to 30 ms (PMIC_PGOOD low time vs tCTS2 min 24.7 ms)"), ("S91c", "S9-1c S1 to 30 ms, Buck2 UV -29 mV override (Kimm)")):
    P(); P(f"### {title}")
    P("| Run | NR_MIN V | PG asserted at ms | PG re-release ms | PG low duration ms | margin to 24.7 ms | n PG falls |"); P("|---|---|---|---|---|---|---|")
    for k, v in grp(tag + "_").items():
        if v.get("_failed"): P(f"| {k} | FAILED: {v['_failed']} |||||| "); continue
        tl = v.get("tlo_pg", 0)
        P(f"| {k} | {v['nr_min']:.4f} | {ms(g(v, 'tpg_fall'))} | {ms(g(v, 'tpg_rise'))} | {tl*1e3:.3f} | {24.7 - tl*1e3:.2f} | - |")
# ---- S9-2
P(); P("### S9-2 start-up (max C, SINIT 0, TL 95m)")
P("| Run | failed | last rail in window ms | NRESET release ms | margin ms | V10 before release max V | V10/V12/V18/V33 at release V | NRESET 2nd rise (chatter) ms | NR min 95-110 ms V | PG release ms |")
P("|---|---|---|---|---|---|---|---|---|---|")
for k, v in grp("S92_").items():
    if v.get("_failed"): P(f"| {k} | FAILED {v['_failed']} |||||||||"); continue
    P(f"| {k} | no | {ms(g(v, 't_all_in'))} | {ms(g(v, 'tnr_rel'))} | {ms(g(v, 'tnr_margin'))} | {v.get('v10_pre', float('nan')):.4f} | "
      f"{v.get('v10_atrel', float('nan')):.3f}/{v.get('v12_atrel', float('nan')):.3f}/{v.get('v18_atrel', float('nan')):.3f}/{v.get('v33_atrel', float('nan')):.3f} | "
      f"{ms(g(v, 'tnr_rise2'))} | {v.get('nr_min_burst', float('nan')):.3f} | {ms(g(v, 'tpg_rel'))} |")
# ---- S9-3
P(); P("### S9-3 sustained rail faults (FT 1 ms, FTR 81 ms)")
P("| Fault | Variant | Corner | asserts | detection (TNR_FALL - FT) ms | release (TNR_RISE - FTR) ms | rail at assert V | NR low total ms | note |"); P("|---|---|---|---|---|---|---|---|---|")
RV = {"1V0": "v10_at_fall", "1V2": "v12_at_fall", "1V8a": "v18_at_fall", "1V8b": "v18_at_fall", "3V3": "v33_at_fall"}
for k, v in sorted(grp("S93_").items()):
    m = re.match(r"S93_(\w+?)_(S\d\w*?)_(K\w+?)(_CH1)?_SIM010", k); f, sv, kc, ch = m.groups()
    if v.get("_failed"): P(f"| {f} | {sv} | {kc}{ch or ''} | FAILED | | | | | {v['_failed'][:90]} |"); continue
    a = v.get("tnr_fall") is not None
    rel = v.get("tnr_rise"); rel = rel - 81e-3 if (a and rel and rel > 81e-3) else None
    P(f"| {f} | {sv} | {kc}{ch or ''} | {'yes' if a else 'no'} | {ms(g(v, 'tnr_fall'), 1e-3) if a else '-'} | {ms(rel) if rel is not None else ('not released' if a else '-')} | "
      f"{(format(v.get(RV[f], float('nan')), '.4f') if a else '-')} | {v.get('tlo_nr', 0)*1e3:.2f} | NR_MIN {v.get('nr_min', 0):.3f} |")
# ---- S9-4
P(); P("### S9-4 3.3 V brown-out")
P("| Case | Variant | Corner | asserts | assert at ms | V33 at assert V | released at ms | NR low total ms | V33 min V |"); P("|---|---|---|---|---|---|---|---|---|")
for k, v in sorted(grp("S94_").items()):
    m = re.match(r"S94_(\w+?)_(S\d\w*?)_(K\w+?)_SIM010", k); c, sv, kc = m.groups()
    if v.get("_failed"): P(f"| {c} | {sv} | {kc} | FAILED | | | | | {v['_failed'][:90]} |"); continue
    a = v.get("tnr_fall") is not None
    P(f"| {c} | {sv} | {kc} | {'yes' if a else 'no'} | {ms(g(v, 'tnr_fall')) if a else '-'} | {v.get('v33_at_fall', float('nan')):.4f} | "
      f"{(ms(g(v, 'tnr_rise')) if g(v, 'tnr_rise') else 'NOT RELEASED') if a else '-'} | {v.get('tlo_nr', 0)*1e3:.2f} | {v.get('v33_min', 0):.4f} |")
# ---- S9-5 / S9-6
P(); P("### S9-5 harness / S9-6 MR")
for k, v in sorted({**grp("S95_"), **grp("S96_")}.items()):
    P(f"- {k}: " + ", ".join(f"{a}={b:.6g}" for a, b in v.items() if isinstance(b, float) and a in ("nr_min", "tnr_fall", "s2_max", "trec", "nr_at_100")) + (" (none: no assertion)" if "tnr_fall" not in v and k.startswith("S95") else ""))
(H / "S9_SIM010_tables.md").write_text("\n".join(out) + "\n")
print("\n".join(out))
