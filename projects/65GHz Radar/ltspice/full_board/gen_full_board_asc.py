"""Build one LTspice schematic (full_board.asc) holding every part of system_topology.net.
Viewing only: not a simulation model. Connections are made by net labels at each pin."""
import pathlib, re
here = pathlib.Path(__file__).resolve().parent
net = here.parents[1] / "circuit_design/system_topology.net"
TWO = {"R": ("res", (16,16), (16,96)), "C": ("cap", (16,0), (16,64)),
       "L": ("ind", (16,16), (16,96)), "FB": ("ind", (16,16), (16,96)),
       "F": ("res", (16,16), (16,96)), "D": ("diode", (16,0), (16,64))}
parts, sheets, sheet = [], [], None
for l in open(net):
    if l.startswith("## SHEET"): sheet = l[3:].strip(); sheets.append(sheet); continue
    if l.startswith("## "): sheet = None; continue
    if sheet is None or not l.strip() or l.startswith("#"): continue
    body, _, note = l.partition("#")
    f = [x.strip() for x in body.split("|")]
    if len(f) < 5: continue
    pins = []
    for t in f[4].split():
        if "=" in t:
            p, n = t.split("=", 1); n = n.split(":")[0]
            pins.append((p, n))
    parts.append(dict(ref=f[0], val=f[1], mpn=f[2], fp=f[3], pins=pins, sheet=sheet,
                      dnp=len(f) > 5 and "DNP" in f[5], note=note.strip()))
def flagname(n, ref, p):
    if n == "GND": return "0"
    if n == "NC": return None
    return re.sub(r"[^A-Za-z0-9_+\-.]", "_", n)
def make_block(p):
    name = "blk_" + re.sub(r"[^A-Za-z0-9_]", "_", p["ref"])
    pins = p["pins"]; half = (len(pins) + 1) // 2
    left, right = pins[:half], pins[half:]
    h = max(len(left), len(right)) * 32 + 32
    w = 160 if len(pins) > 4 else 96
    s = ["Version 4", "SymbolType BLOCK", f"RECTANGLE Normal {-w} 0 {w} {h}",
         f"WINDOW 0 0 -16 Bottom 2", f"WINDOW 3 0 {h+8} Top 2",
         "SYMATTR Prefix X", f"SYMATTR Value {p['val']}", f"SYMATTR Description {p['mpn']}"]
    pos, order = {}, 1
    for side, lst, x, just in (("L", left, -w-32, "LEFT"), ("R", right, w+32, "RIGHT")):
        for i, (pn, _) in enumerate(lst):
            y = 32 + 32 * i
            s += [f"LINE Normal {x} {y} {-w if side=='L' else w} {y}",
                  f"PIN {x} {y} {just} 8", f"PINATTR PinName {pn}", f"PINATTR SpiceOrder {order}"]
            pos[(pn, order)] = (x, y); order += 1
    (here / f"{name}.asy").write_text("\n".join(s) + "\n", encoding="latin-1")
    return name, [(pn, n, pos[(pn, k + 1)]) for k, (pn, n) in enumerate(pins)], 2*w + 160, h + 120
out = ["Version 4", "SHEET 1 20000 20000"]
X0, Y = 0, 0
for sh in sheets:
    out.append(f"TEXT {X0} {Y} Left 7 ;{sh}"); Y += 128
    x, rowh = X0, 0
    for p in [q for q in parts if q["sheet"] == sh]:
        pre = re.match(r"[A-Z]+", p["ref"]).group()
        two = pre in TWO and len(p["pins"]) == 2
        if two:
            sym, a, b = TWO[pre]; pins = [(p["pins"][0][0], p["pins"][0][1], a), (p["pins"][1][0], p["pins"][1][1], b)]
            if pre == "D":  # LTspice diode: anode top, cathode bottom
                d = dict(p["pins"]); pins = [("A", d.get("A", p["pins"][0][1]), a), ("K", d.get("K", p["pins"][1][1]), b)]
            w, h = 320, 260
        else:
            sym, pins, w, h = make_block(p)
        if x + w > X0 + 6000: x = X0; Y += rowh; rowh = 0
        out += [f"SYMBOL {sym} {x} {Y} R0", f"SYMATTR InstName {p['ref']}",
                f"SYMATTR Value {p['val'] + (' DNP' if p['dnp'] else '')}"]
        for pn, n, (px, py) in pins:
            fx, fy = x + px, Y + py; nm = flagname(n, p["ref"], pn)
            if nm is None: out.append(f"TEXT {fx+8} {fy} Left 1 ;NC"); continue
            ex = fx + (-64 if (not two and px < 0) else 64 if not two else 0)
            ey = fy + ((-32 if py <= 16 else 32) if two else 0)
            out += [f"WIRE {fx} {fy} {ex} {ey}", f"FLAG {ex} {ey} {nm}"]
        out.append(f"TEXT {x} {Y+h-40} Left 1 ;{p['mpn']} | {p['fp']}")
        x += w; rowh = max(rowh, h + 100)
    Y += rowh + 400
out.append(f"TEXT 0 -400 Left 8 ;65 GHz Radar full board (all {len(parts)} parts, from system_topology.net). VIEW ONLY - not a simulation model. Connections are by net label.")
(here / "full_board.asc").write_text("\n".join(out) + "\n", encoding="latin-1")
print(len(parts), "parts,", len(list(here.glob('*.asy'))), "block symbols")
