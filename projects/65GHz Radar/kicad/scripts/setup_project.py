#!/usr/bin/env python3
"""PCB_001: write net classes / design rules into radar65.kicad_pro, the custom DRC rules file,
and the 6-layer hybrid stack-up (schematic_design.md s.5) into the board file."""
import json, re
import netparse as NP
K = NP.PRJ / "kicad"
pro = K / "project" / "radar65.kicad_pro"
d = json.load(open(pro))
def nc(name, clr, tw, vd=0.4, vdr=0.2, prio=0):
    return {"name": name, "clearance": clr, "track_width": tw, "via_diameter": vd, "via_drill": vdr,
            "microvia_diameter": 0.25, "microvia_drill": 0.1, "diff_pair_width": 0.1, "diff_pair_gap": 0.1,
            "diff_pair_via_gap": 0.25, "wire_width": 6, "bus_width": 12, "line_style": 0,
            "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)", "priority": prio}
d["net_settings"] = {
    "classes": [nc("Default", 0.1, 0.15, prio=2147483647),
                nc("RF_60GHz", 0.1, 0.218, prio=0),           # GCPW 0.218 / gap 0.100 (EM-0)
                nc("PWR_HI", 0.15, 0.6, 0.45, 0.25, prio=1),   # IPC-2152: 0.6 mm 1 oz outer ~2.5 A @ 10 C rise
                nc("PWR", 0.12, 0.3, prio=2), nc("DAMPER", 0.15, 1.0, prio=3)],
    "meta": {"version": 4},
    "net_colors": None,
    "netclass_assignments": None,
    "netclass_patterns": [{"netclass": "RF_60GHz", "pattern": "RF_*"}, {"netclass": "RF_60GHz", "pattern": "CPN*"},
                          {"netclass": "PWR_HI", "pattern": "VIN_*"}, {"netclass": "PWR_HI", "pattern": "VB*_1V*"},
                          {"netclass": "PWR_HI", "pattern": "VDD_1V0_RF"}, {"netclass": "PWR_HI", "pattern": "SW_B*"},
                          {"netclass": "PWR", "pattern": "VDD_*"}, {"netclass": "DAMPER", "pattern": "N_D[0-9]*"}]}
d["board"]["design_settings"]["rules"] = {
    "min_clearance": 0.1, "min_track_width": 0.1, "min_connection": 0.1,
    "min_via_diameter": 0.25, "min_via_annular_width": 0.075, "min_through_hole_diameter": 0.1,
    "min_microvia_diameter": 0.25, "min_microvia_drill": 0.1, "min_hole_to_hole": 0.2, "min_hole_clearance": 0.15,
    "min_copper_edge_clearance": 0.3, "min_silk_clearance": 0.0, "min_text_height": 0.6, "min_text_thickness": 0.08,
    "allow_microvias": True, "allow_blind_buried_vias": False, "use_height_for_length_calcs": True,
    "solder_mask_to_copper_clearance": 0.0, "min_resolved_spokes": 1, "min_groove_width": 0.0}
d["board"]["design_settings"]["defaults"] = {"board_outline_line_width": 0.1, "copper_line_width": 0.2, "copper_text_size_h": 1.0,
    "copper_text_size_v": 1.0, "copper_text_thickness": 0.15, "silk_line_width": 0.12, "silk_text_size_h": 0.8,
    "silk_text_size_v": 0.8, "silk_text_thickness": 0.12, "fab_line_width": 0.1, "other_line_width": 0.1,
    "pads": {"drill": 0.8, "height": 1.6, "width": 1.6}, "zones": {"min_clearance": 0.15}}
d["meta"]["filename"] = "radar65.kicad_pro"
json.dump(d, open(pro, "w"), indent=2)
(K / "project" / "radar65.kicad_dru").write_text('''(version 1)
# PCB_001 custom rules (65GHz Radar rev 0.5-draft)
(rule "RF GCPW gap"
  (condition "A.NetClass == 'RF_60GHz' && B.Net == 'GND' && A.Type != 'Pad'")
  (constraint clearance (min 0.1)))
(rule "Antenna copper width (pads, 59 um series line)"
  (condition "A.Type == 'Pad' && A.NetClass == 'RF_60GHz'")
  (constraint track_width (min 0.059)))
(rule "BGA via-in-pad: through via 0.20/0.35 inside 0.32 land"
  (condition "A.Type == 'Via' && A.insideCourtyard('U1')")
  (constraint hole_to_hole (min 0.3))
  (constraint annular_width (min 0.075)))
(rule "Microvia fence"
  (condition "A.Via_Type == 'Micro'")
  (constraint hole_size (min 0.1))
  (constraint via_diameter (min 0.25)))
''')
import shutil
shutil.copy(K / "project" / "radar65.kicad_dru", K / "pcb" / "radar65.kicad_dru")
# stack-up injection
STACK = [("F.SilkS", "Top Silk Screen", None), ("F.Paste", "Top Solder Paste", None),
         ("F.Mask", "Top Solder Mask", 0.015),
         ("F.Cu", "copper", 0.035), ("dielectric 1", "core", (0.102, "RO4835IND LoPro", 3.48, 0.0037)),
         ("In1.Cu", "copper", 0.018), ("dielectric 2", "prepreg", (0.20, "FR4 high-Tg (370HR-class)", 4.0, 0.02)),
         ("In2.Cu", "copper", 0.070), ("dielectric 3", "core", (0.20, "FR4 high-Tg (370HR-class)", 4.2, 0.02)),
         ("In3.Cu", "copper", 0.070), ("dielectric 4", "prepreg", (0.20, "FR4 high-Tg (370HR-class)", 4.0, 0.02)),
         ("In4.Cu", "copper", 0.035), ("dielectric 5", "core", (0.20, "FR4 high-Tg (370HR-class)", 4.2, 0.02)),
         ("B.Cu", "copper", 0.035), ("B.Mask", "Bottom Solder Mask", 0.015), ("B.Paste", "Bottom Solder Paste", None),
         ("B.SilkS", "Bottom Silk Screen", None)]
s = ["(stackup"]
for nm, ty, th in STACK:
    if isinstance(th, tuple):
        t, mat, er, tand = th
        s.append(f'(layer "{nm}" (type "{ty}") (thickness {t}) (material "{mat}") (epsilon_r {er}) (loss_tangent {tand}))')
    elif th is None:
        s.append(f'(layer "{nm}" (type "{ty}"))')
    else:
        s.append(f'(layer "{nm}" (type "{ty}") (thickness {th}))')
s.append('(copper_finish "ImAg") (dielectric_constraints yes))')
pcb = K / "pcb" / "radar65.kicad_pcb"
t = pcb.read_text()
t = re.sub(r"\(stackup.*?\(dielectric_constraints \w+\)\s*\)", "", t, flags=re.S)
t = t.replace("(setup", "(setup\n" + "\n".join(s), 1)
t = re.sub(r"\(general\s*\(thickness [0-9.]+\)", "(general\n(thickness 1.17)", t, count=1)
pcb.write_text(t)
print("project + stackup written")
