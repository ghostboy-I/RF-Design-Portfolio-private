#!/usr/bin/env python3
"""SIM_008 sensitivity: Buck2 PGOOD UV threshold at the datasheet worst case (-29 mV, SNVSAW2B EC limit) instead of the model's -40 mV typ.
Test-bench override of the Bok Buck2 UV term only, clearly labelled; not a circuit change. Usage: genuv.py <KS> <TDG> <J...>"""
import sys, gen10
out = []
for J in sys.argv[3:]:
    n = gen10.s71(float(sys.argv[1]), int(sys.argv[2]), int(J)); s = (gen10.H / f"{n}.cir").read_text()
    assert s.count("u(V(FB_B2_S)-({VO2}-0.04))") == 1
    s = s.replace("u(V(FB_B2_S)-({VO2}-0.04))", "u(V(FB_B2_S)-({VO2}-0.029))").replace("\n* pdn_template10", "\n* SENSITIVITY: Buck2 UV threshold -29 mV (datasheet worst) in Bok\n* pdn_template10", 1)
    m = n.replace("SP81_", "SP82UV_"); (gen10.H / f"{m}.cir").write_text(s); out.append(m)
print(" ".join(out))
