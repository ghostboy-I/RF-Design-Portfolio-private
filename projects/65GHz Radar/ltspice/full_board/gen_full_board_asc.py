"""Build one LTspice schematic (full_board.asc) holding every part of system_topology.net,
with every connection drawn as a wire. VIEW ONLY: no models, not a simulation.
Layout: each sheet is a row of parts with all pins on the bottom edge (unique x per pin).
Under each row, every net used there has its own horizontal bus track (unique y); each pin
drops vertically to its net's track. Wires only touch at their own net's endpoints, so there
are no accidental connections. Nets that span sheets are joined by one vertical riser per net
on the left side, on a unique x per net."""
import pathlib, re, collections
here = pathlib.Path(__file__).resolve().parent
src = here.parents[1] / "circuit_design/system_topology.net"
for f in here.glob("*.asy"): f.unlink()
parts, sheets, sheet = [], [], None
for l in open(src):
    if l.startswith("## SHEET"): sheet = l[3:].strip(); sheets.append(sheet); continue
    if l.startswith("## "): sheet = None; continue
    if sheet is None or not l.strip() or l.startswith("#"): continue
    body = l.partition("#")[0]; f = [x.strip() for x in body.split("|")]
    if len(f) < 5: continue
    pins = [(t.split("=",1)[0], t.split("=",1)[1].split(":")[0]) for t in f[4].split() if "=" in t]
    parts.append(dict(ref=f[0], val=f[1], mpn=f[2], fp=f[3], pins=pins, sheet=sheet,
                      dnp=len(f) > 5 and "DNP" in f[5]))
safe = lambda s: re.sub(r"[^A-Za-z0-9_]", "_", s)
GLYPH = {  # body drawn between two pins 64 apart, centred at x=32, y 0..48
 "R": ["LINE Normal 0 40 8 40","LINE Normal 8 40 12 32","LINE Normal 12 32 20 48","LINE Normal 20 48 28 32",
       "LINE Normal 28 32 36 48","LINE Normal 36 48 44 32","LINE Normal 44 32 52 48","LINE Normal 52 48 56 40","LINE Normal 56 40 64 40"],
 "C": ["LINE Normal 0 40 28 40","LINE Normal 28 24 28 56","LINE Normal 36 24 36 56","LINE Normal 36 40 64 40"],
 "L": ["LINE Normal 0 40 8 40","ARC Normal 8 32 24 48 24 40 8 40","ARC Normal 24 32 40 48 40 40 24 40",
       "ARC Normal 40 32 56 48 56 40 40 40","LINE Normal 56 40 64 40"],
 "D": ["LINE Normal 0 40 24 40","LINE Normal 24 28 24 52","LINE Normal 24 28 40 40","LINE Normal 24 52 40 40",
       "LINE Normal 40 28 40 52","LINE Normal 40 40 64 40"],
}
GLYPH["FB"] = GLYPH["L"]; GLYPH["F"] = ["RECTANGLE Normal 12 32 52 48","LINE Normal 0 40 64 40"]
def make_sym(p):
    pre = re.match(r"[A-Z]+", p["ref"]).group(); n = len(p["pins"])
    name = "fb_" + safe(p["ref"]); s = ["Version 4", "SymbolType BLOCK"]
    if pre in GLYPH and n == 2:
        if pre == "D":
            d = dict(p["pins"]); p["pins"] = [("A", d.get("A", p["pins"][0][1])), ("K", d.get("K", p["pins"][1][1]))]
        s += GLYPH[pre] + ["LINE Normal 0 40 0 96","LINE Normal 64 40 64 96",
             "WINDOW 0 32 0 Bottom 1","WINDOW 3 32 16 Bottom 1"]
        xs = [0, 64]; width = 64
    else:
        width = max(96, 32 * (n - 1)); xs = [32 * i for i in range(n)]
        s += [f"RECTANGLE Normal -16 0 {width+16} 64", f"WINDOW 0 {width//2} 24 Center 2", f"WINDOW 3 {width//2} 48 Center 1"]
        for x in xs: s.append(f"LINE Normal {x} 64 {x} 96")
    s += ["SYMATTR Prefix X", f"SYMATTR Value {p['val']}", f"SYMATTR Description {p['mpn']}"]
    for i, ((pn, _), x) in enumerate(zip(p["pins"], xs)):
        s += [f"PIN {x} 96 VTOP 8", f"PINATTR PinName {pn}", f"PINATTR SpiceOrder {i+1}"]
    (here / f"{name}.asy").write_text("\n".join(s) + "\n", encoding="latin-1")
    return name, xs, width
out = ["Version 4", "SHEET 1 100000 100000"]
W = []  # wires
def wire(x1, y1, x2, y2):
    if (x1, y1) != (x2, y2): W.append(f"WIRE {x1} {y1} {x2} {y2}")
nets = sorted({n for p in parts for _, n in p["pins"] if n != "NC"})
RISER_X0 = 0; riser_x = {n: RISER_X0 + 16 * i for i, n in enumerate(nets)}
X0 = RISER_X0 + 16 * len(nets) + 400
Y = 0; track_ends = collections.defaultdict(list)  # net -> [(y_track, xmin)]
for sh in sheets:
    out.append(f"TEXT {X0} {Y} Left 6 ;{sh}"); Y += 160
    x = X0; drops = collections.defaultdict(list)
    for p in [q for q in parts if q["sheet"] == sh]:
        sym, xs, width = make_sym(p)
        out += [f"SYMBOL {sym} {x} {Y} R0", f"SYMATTR InstName {p['ref']}",
                f"SYMATTR Value {p['val'] + (' (DNP)' if p['dnp'] else '')}",
                f"TEXT {x} {Y-24} Left 0 ;{p['mpn']}  [{p['fp'].split(':')[-1]}]"]
        for (pn, n), px in zip(p["pins"], xs):
            if n == "NC": out.append(f"TEXT {x+px} {Y+112} VLeft 0 ;NC"); continue
            drops[n].append(x + px); out.append(f"TEXT {x+px-4} {Y+112} VLeft 0 ;{n}")
        x += width + 192
    yt = Y + 400
    for n in sorted(drops, key=lambda k: min(drops[k])):
        for px in drops[n]: wire(px, Y + 96, px, yt)
        xs = sorted(drops[n]); wire(xs[0], yt, xs[-1], yt)
        track_ends[n].append((yt, xs[0])); yt += 32
    Y = yt + 400
# cross-sheet: extend each track left to its net's riser, riser joins them all
for n, ends in track_ends.items():
    if len(ends) < 2: continue
    rx = riser_x[n]
    for yt, xmin in ends: wire(rx, yt, xmin, yt)
    ys = [e[0] for e in ends]; wire(rx, min(ys), rx, max(ys))
    out.append(f"TEXT {rx-4} {min(ys)-16} VLeft 0 ;{n}")
for n, ends in track_ends.items():  # one label per net, at the start of its first track (name only, wire carries the connection)
    yt, xmin = ends[0]; out.append(f"FLAG {xmin} {yt} {'0' if n=='GND' else n}")
out.insert(2, f"TEXT {X0} -600 Left 8 ;65 GHz Radar full board: all {len(parts)} parts, every connection drawn as a wire. VIEW ONLY (no models).")
(here / "full_board.asc").write_text("\n".join(out[:2] + W + out[2:]) + "\n", encoding="latin-1")
print(len(parts), "parts", len(nets), "nets", len(W), "wires")
