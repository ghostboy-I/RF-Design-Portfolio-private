#!/usr/bin/env python3
"""PCB_001: generate the hierarchical KiCad schematic from circuit_design/system_topology.net.
Every pin gets a global label carrying its netlist net name (connectivity is by name, so the
exported KiCad netlist must equal system_topology.net; check_netlist.py verifies that)."""
import uuid, json
from pathlib import Path
import netparse as NP

OUT = NP.PRJ / "kicad"
PROJ = "radar65"
NS = uuid.UUID("6a1c0f52-65a0-4e3b-9d2e-000000000065")
U = lambda s: str(uuid.uuid5(NS, s))
ROOT = U("root")
BALLS = [l.strip() for l in open(Path(__file__).with_name("iwr6843_abl0161_balls.txt")) if l.strip() and not l.startswith("#")]

def fp_of(c):
    import footprints as F
    return F.FP_ASSIGN[c["ref"]][0]

def q(s): return '"' + str(s).replace('\\', '\\\\').replace('"', '\\"') + '"'

def pins_of(c):
    pl = NP.sym_pins(c)
    if c["ref"] == "U1":
        have = {p for p, _, _ in pl}
        assert have <= set(BALLS), have - set(BALLS)
        pl += [(b, b, None) for b in BALLS if b not in have]
    return pl

def symbol_def(name, pins, ref_prefix):
    n = len(pins); left = (n + 1) // 2
    h = max(left, n - left) * 2.54
    w = 15.24 if n > 4 else 7.62
    lines = [f'(symbol {q(PROJ + ":" + name)} (pin_names (offset 0.5)) (exclude_from_sim no) (in_bom yes) (on_board yes)',
             f'(property "Reference" {q(ref_prefix)} (at 0 {h/2+2.54:.2f} 0) (effects (font (size 1.27 1.27))))',
             f'(property "Value" {q(name)} (at 0 {-h/2-2.54:.2f} 0) (effects (font (size 1.27 1.27))))',
             '(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
             '(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))',
             f'(symbol {q(name + "_0_1")} (rectangle (start {-w/2:.2f} {h/2+1.27:.2f}) (end {w/2:.2f} {-h/2-1.27:.2f}) (stroke (width 0.254) (type default)) (fill (type background))))',
             f'(symbol {q(name + "_1_1")}']
    loc = []
    for k, (num, nm, _) in enumerate(pins):
        if k < left:
            x, y, a = -w/2 - 2.54, h/2 - k*2.54 - 1.27 + 1.27, 0
        else:
            x, y, a = w/2 + 2.54, h/2 - (k-left)*2.54, 180
        y = round(y / 1.27) * 1.27
        lines.append(f'(pin passive line (at {x:.2f} {y:.2f} {a}) (length 2.54) (name {q(nm)} (effects (font (size 1.0 1.0)))) (number {q(num)} (effects (font (size 1.0 1.0)))))')
        loc.append((x, y, a))
    lines.append(')')
    lines.append(')')
    return "\n".join(lines), loc, h

def main():
    import footprints as F
    comps, sheets = NP.parse()
    symlib, symcache, placed = {}, {}, {s: [] for s, _ in sheets}
    for c in comps:
        pins = pins_of(c)
        key = (c["ref"].rstrip("0123456789"), tuple((p, n) for p, n, _ in pins))
        if key not in symcache:
            if len(pins) > 6 or c["ref"].startswith(("U", "J", "ANT", "CPN", "Y", "SW")):
                name = c["mpn"].split("_", 1)[-1].replace(",", "_") if not c["ref"].startswith(("ANT", "CPN")) else c["fp_candidate"].split(":")[1]
                name = f'{key[0]}_{name}_{len(pins)}p'
            else:
                name = f'{key[0]}_{len(pins)}pin_' + "_".join(n.replace("+", "P").replace("-", "M") for _, n, _ in pins)
            base, i = name, 2
            while name in symlib: name = f"{base}_{i}"; i += 1
            symlib[name] = symbol_def(name, pins, key[0])
            symcache[key] = name
        placed[c["sheet"]].append((c, symcache[key], pins))
    # project symbol library file
    (OUT / "library").mkdir(exist_ok=True)
    (OUT / "library" / f"{PROJ}.kicad_sym").write_text(
        "(kicad_symbol_lib (version 20231120) (generator \"pcb001_gen_sch\")\n" +
        "\n".join(v[0].replace(f'"{PROJ}:', '"') for v in symlib.values()) + "\n)\n")
    sheet_uuid = {s: U(f"sheet{s}") for s, _ in sheets}
    paths = {}
    for s, title in sheets:
        items, used = [], set()
        X, Y, colw, maxh = 40.64, 40.64, 0, 0
        for c, sname, pins in placed[s]:
            body, loc, h = symlib[sname]
            if Y + h + 20 > 800: X += colw + 10.16; Y = 40.64; colw = 0
            ox, oy = round(X / 2.54) * 2.54 + 30.48, round((Y + h/2 + 5) / 2.54) * 2.54
            su = U(f"sym:{c['ref']}")
            paths[c["ref"]] = f"/{sheet_uuid[s]}/{su}"
            fp = F.FP_ASSIGN[c["ref"]][0]
            props = [("Reference", c["ref"], 0, -h/2 - 3.81, False), ("Value", c["value"], 0, h/2 + 3.81, False),
                     ("Footprint", fp, 0, h/2 + 6.35, True), ("Datasheet", "", 0, 0, True),
                     ("Manufacturer", c["manufacturer"], 0, 0, True), ("MPN", c["mpn"], 0, 0, True),
                     ("Notes", c["note"], 0, 0, True)]
            if c["mpn_unverified"]: props.append(("MPN_status", "UNVERIFIED (netlist flag)", 0, 0, True))
            unv = [p for p, n, u in c["pins"] if u]
            if unv: props.append(("UNVERIFIED_pins", " ".join(unv), 0, 0, True))
            pr = "\n".join(f'(property {q(k)} {q(v)} (at {ox+dx:.2f} {oy+dy:.2f} 0) (effects (font (size 1.27 1.27)){" (hide yes)" if hd else ""}))' for k, v, dx, dy, hd in props)
            pinl = "\n".join(f'(pin {q(p)} (uuid {q(U(c["ref"]+":"+p))}))' for p, _, _ in pins)
            items.append(f'(symbol (lib_id {q(PROJ+":"+sname)}) (at {ox:.2f} {oy:.2f} 0) (unit 1) (exclude_from_sim no) (in_bom {"no" if c["ref"].startswith(("ANT", "CPN")) else "yes"}) (on_board yes) (dnp {"yes" if c["dnp"] else "no"}) (uuid {q(su)})\n{pr}\n{pinl}\n(instances (project {q(PROJ)} (path {q("/"+ROOT+"/"+sheet_uuid[s])} (reference {q(c["ref"])}) (unit 1)))))')
            used.add(sname)
            for (num, nm, net), (px, py, a) in zip(pins, loc):
                sx, sy = ox + px, oy - py
                if net is None:
                    items.append(f'(no_connect (at {sx:.2f} {sy:.2f}) (uuid {q(U("nc:"+c["ref"]+num))}))')
                else:
                    ang, just = (180, "right") if a == 0 else (0, "left")
                    items.append(f'(global_label {q(net)} (shape passive) (at {sx:.2f} {sy:.2f} {ang}) (fields_autoplaced yes) (effects (font (size 1.0 1.0)) (justify {just})) (uuid {q(U("gl:"+c["ref"]+num))}))')
            colw = max(colw, 75); Y += h + 15
        libs = "\n".join(symlib[n][0] for n in sorted(used))
        txt = (f'(kicad_sch (version 20231120) (generator "pcb001_gen_sch") (generator_version "8.0") (uuid {q(sheet_uuid[s])}) (paper "A0")\n'
               f'(title_block (title {q(f"65GHz Radar - sheet {s}: {title}")}) (rev "0.5-draft") (comment 1 "Generated by kicad/scripts/gen_sch.py from circuit_design/system_topology.net (rev 0.4 CD_009)") (comment 2 "PCB_001"))\n'
               f'(lib_symbols\n{libs}\n)\n' + "\n".join(items) + "\n)\n")
        (OUT / "schematic" / f"sheet{s}.kicad_sch").write_text(txt)
    # root
    sh = []
    for k, (s, title) in enumerate(sheets):
        x, y = 30 + (k % 4) * 60, 40 + (k // 4) * 40
        sh.append(f'(sheet (at {x} {y}) (size 45 20) (fields_autoplaced yes) (stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0000)) (uuid {q(sheet_uuid[s])})\n'
                  f'(property "Sheetname" {q(f"S{s} {title.split(" (")[0]}".replace("/", "-"))} (at {x} {y-0.7} 0) (effects (font (size 1.27 1.27)) (justify left bottom)))\n'
                  f'(property "Sheetfile" {q(f"../schematic/sheet{s}.kicad_sch")} (at {x} {y+20.6} 0) (effects (font (size 1.27 1.27)) (justify left top)))\n'
                  f'(instances (project {q(PROJ)} (path {q("/"+ROOT)} (page {q(str(s+1))})))))')
    root = (f'(kicad_sch (version 20231120) (generator "pcb001_gen_sch") (generator_version "8.0") (uuid {q(ROOT)}) (paper "A3")\n'
            f'(title_block (title "65GHz Radar - IWR6843 people-tracking radar (root)") (rev "0.5-draft") (date "2026-12-06") (comment 1 "PCB_001: hierarchical sheets follow system_topology.net SHEET 1-8"))\n'
            '(lib_symbols)\n' + "\n".join(sh) + '\n(sheet_instances (path "/" (page "1")))\n)\n')
    (OUT / "project" / f"{PROJ}.kicad_sch").write_text(root)
    json.dump(paths, open(OUT / "scripts" / "sym_paths.json", "w"), indent=0)
    print("symbols", len(symlib), "components", len(comps))

if __name__ == "__main__":
    main()
