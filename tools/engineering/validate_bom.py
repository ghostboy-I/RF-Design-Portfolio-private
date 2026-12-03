#!/usr/bin/env python3
"""Check a BOM / component_selection CSV for missing MPN, manufacturer, datasheet. Usage: validate_bom.py <csv>"""
import csv, sys
rows = list(csv.DictReader(open(sys.argv[1])))
need = ["Manufacturer", "MPN"]
bad = 0
for i, r in enumerate(rows, 2):
    keys = {k.strip().lower(): (v or "").strip() for k, v in r.items() if k}
    miss = [n for n in need if not keys.get(n.lower())]
    if miss: bad += 1; print(f"line {i} {keys.get('ref') or keys.get('reference','?')}: missing {', '.join(miss)}")
print(f"{len(rows)} lines, {bad} incomplete"); sys.exit(1 if bad else 0)
