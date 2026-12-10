"""PCB_001 footprint assignment + generator for project footprints (kicad/library/radar65.pretty).
Every assignment carries a verification status and source. Antenna geometry: CD_009 / EM_005 (mm)."""
from pathlib import Path
import netparse as NP
SYS = "/usr/share/kicad/footprints"
LIBDIR = NP.PRJ / "kicad" / "library" / "radar65.pretty"

# ----------------------------------------------------------------- antenna geometry of record
GCPW_W, GCPW_GAP, GCPW_GW = 0.218, 0.100, 0.8          # EM-0 / emlib.gcpw_feed
FENCE_D, FENCE_OFF, FENCE_PITCH = 0.100, 0.100, 0.300   # via d, offset from gap edge, pitch (emlib)
MSL_W, MSL_L = 0.232, 0.150
PATCH_W, WS, LS = 1.605, 0.059, 1.357
RX_L = [1.269, 1.257, 1.244, 1.232, 1.219, 1.207]
RX_FEED = [(0.380, 0.800)]                               # CD_009 QWT (FAB-QWT +/-20 um)
TX_L = [1.252, 1.239, 1.227, 1.214]
TX_FEED = [(0.292, 1.154), (0.085, 1.376)]               # CD_005 2-section (unchanged)

def column(Ls, feed):
    """list of (w, y0, y1) copper rectangles, origin = end of GCPW (feed reference), column towards -y"""
    r, y = [(MSL_W, 0.0, -MSL_L)], -MSL_L
    for w, l in feed: r.append((w, y, y - l)); y -= l
    for k, L in enumerate(Ls):
        r.append((PATCH_W, y, y - L)); y -= L
        if k < len(Ls) - 1: r.append((WS, y, y - LS)); y -= LS
    return r, -y

# ----------------------------------------------------------------- assignment table
# ref-pattern -> (footprint, status, source)
V, UV = "VERIFIED", "UNVERIFIED"
def std(lib, name): return f"{lib}:{name}"
FP_ASSIGN = {}
def _assign():
    comps, _ = NP.parse()
    for c in comps:
        cand = c["fp_candidate"]; ref = c["ref"]
        lib, _, name = cand.partition(":")
        st, src = V, "KiCad 10.0.8 library, IPC-7351 nominal; size code matches MPN package"
        if ref == "U1":
            fp, st, src = "radar65:TI_ABL0161_FCBGA-161_10.4x10.4mm_P0.65mm", V, "TI SWRS219F rev F p.79-80 ABL0161B: 161 balls, 0.65 pitch, land 0.32 mm NSMD (preferred), mask +0.05; ball map from sec 6.2"
        elif ref == "U2":
            fp, st, src = "radar65:Texas_RNF0026C_VQFN-HR-26_4x4.5mm_P0.5mm", V, "TI SNVSAW2B p.73 RNF0026C example board layout 4223207/B (netlist candidate said RNF0026A; datasheet drawing is RNF0026C)"
        elif ref == "U3":
            fp, st, src = "radar65:Macronix_USON-8-1EP_2x3mm_P0.5mm_EP0.2x1.6mm_ESTIMATED", "ESTIMATED-LAND", "PCB_002: package outline [V] Macronix MX25R1635F Rev 1.6 s.19-3 p.81 (D 2.0, E 3.0, e 0.5, b 0.25, L 0.40-0.50, EP 1.6x0.2); NO land pattern in the datasheet -> lands are an IPC-7351-style ESTIMATE (RES_007 2.1): 0.25 x 0.70 mm, toe +0.2 mm, EP 1.6x0.2 land, no vias/traces under EP. Replace with Macronix CAD land when available (PARTS-1)"
        elif ref == "U5":
            fp, st, src = "radar65:SiliconLabs_QFN-24-1EP_4x4mm_P0.5mm_EP2.75x2.75mm", "VERIFIED-MIRROR", "PCB_002: CP2105 DS Rev 1.2 Tables 8/9 pp.10-11 via RES_007 mirror [V-mirror]: C1=C2 3.95 (3.90-4.00), e 0.5, X1 0.25 (0.20-0.30), Y1 0.70 (0.65-0.75), EP 2.75 (2.70-2.80), NSMD mask +0.06, stencil 0.125, EP paste 2x2 x 1.10 mm on 1.30 pitch; pins 1-24 per DS Table 7 / Fig 2 (CD_013 netlist)"
        elif ref == "U6":
            fp, st, src = "radar65:TI_DSK0010C_WSON-10-1EP_2.5x2.5mm_P0.5mm_EP1.2x2mm", V, "PCB_003: TI SNVSBI8E (TPS38-Q1, rev Aug 2023) DSK0010C outline 4225178/A and Example Board Layout: 10x 0.25 x 0.6 mm pads, pitch 0.5, 2.3 mm over pads (pad centres +/-1.15, pad-EP gap 0.25), EP 1.2 x 2.0 (pad EP, NC in silicon, tied to GND per DS 6), NSMD mask 0.07 max, EP paste 1.13 x 1.79 (84 %). Pin 1 top-left, 1-5 down the left side, 6-10 up the right side. KiCad WSON-10 (TPS63030 DSK) not used: its pads are 0.825 long at +/-1.21"
        elif name == "L_Murata_DFE252012F":
            fp, st, src = "radar65:L_Murata_DFE252012F_2.5x2.0mm", V, "PCB_003: Murata Reference Specification DFE252012F (Spec No. J(E)TE243A-0017D-01, docs/datasheets/DFE252012F-R47M_spec.pdf) p.5 Recommended PCB pattern: pads 0.8 x 2.0 mm, gap 1.2, outer 2.8 (centres +/-1.0). Netlist MPN reads DFE252012PD-R47M=P2 (PD series) while the spec is the F series: circuit-designer to confirm the MPN (open)"
        elif name == "L_Coilcraft_XGL4020":
            fp, st, src = "radar65:L_Coilcraft_XGL4020_4.0x4.0mm", "VERIFIED-INFERENCE", "PCB_002: Coilcraft Doc 1529-3 rev 02/19/26 Recommended Land Pattern (RES_007 2.3): pads 0.98 x 3.40 mm, 2.37 mm centre-to-centre (read as pitch, gap 1.39; inference [E], confirm against Coilcraft CAD footprint)"
        elif name == "L_Bourns_SRP4020TA":
            fp, st, src = "radar65:L_Bourns_SRP4021HMT_4.2x4.0mm", "VERIFIED-INFERENCE", "PCB_002: Bourns SRP4021HMT datasheet Recommended Layout (RES_007 2.5): pad width 3.5, outer span 5.2, gap 2.2 -> pads 1.5 x 3.5 at +/-1.85 (pad length by arithmetic [E]). Replaces the SRP4020TA land used in PCB_001"
        elif name == "TestPoint_Keystone_5015_Micro-Minature":
            fp, src = std("TestPoint", "TestPoint_Keystone_5015_Micro_Mini"), "KiCad 10 library name of the netlist candidate (renamed in KiCad 10, same part 5015)"
        elif ref == "J2":
            fp, st, src = "radar65:BarrelJack_SameSky_PJ-202AH_Horizontal", V, "PCB_003: Same Sky PJ-202AH datasheet 07/24/2025 (docs/datasheets/PJ-202AH_datasheet.pdf) p.2 Recommended PCB Layout: centre pin 2.0 mm; pins 1-2 6.00 apart, pin 3 centred 4.70 off-axis, 10.70 to the plug end; slots 1.0 x 3.5 (pin 1), 1.0 x 3.0 (pins 2, 3); pads = slot + 0.5 mm ring. Outline/pin positions identical to the KiCad PJ-102AH footprint (checked), which had 1.6 mm round holes that do not fit the PJ-202AH blades"
        elif ref == "SW1":
            fp, st, src = cand, UV, "KiCad PTS810 land has paired pads 1/1 and 2/2; netlist pins 1,2 -> pad 1 and 3,4 -> pad 2 (pin numbers [U] in netlist)"
        elif ref.startswith("ANT_RX"):
            fp, st, src = "radar65:ANT_RX6_CD009", V, "CD_009 / EM_005 table: MSL 0.232x0.150, QWT 0.380x0.800, patches 1.269..1.207 x W1.605, ws 0.059 ls 1.357"
        elif ref.startswith("ANT_TX"):
            fp, st, src = "radar65:ANT_TX4_CD005", V, "CD_005 table (unchanged in CD_009): MSL 0.232x0.150, S1 0.292x1.154, S2 0.085x1.376, patches 1.252..1.214 x W1.605"
        elif ref == "CPN1":
            fp, st, src = "radar65:CPN_RX6_GSG", V, "copy of ANT_RX6_CD009 + GCPW of the RF_RX1 feed length + GSG 250 um probe launch [E]"
        elif ref in ("CPN2", "CPN3"):
            fp, st, src = f"radar65:CPN_THRU_GSG_{11 if ref=='CPN2' else 21}mm", V, "GCPW 0.218/0.100 thru, L_T = 2x0.5 launch + 10 mm (CPN2), +10 mm (CPN3); net-tie P1-P2"
        else:
            fp = cand
            chip = name.startswith(("R_0402", "R_1206", "C_0402", "C_0603", "C_0805", "C_1206", "L_0603", "LED_0603", "CP_EIA", "Fuse_1812"))
            st = "LIB-STD" if chip else "LIB-UNCHECKED"
            src = "KiCad 10.0.8 library, IPC-7351 nominal for the EIA size code of the MPN" if chip else "KiCad 10.0.8 library land; manufacturer drawing not opened in PCB_001"
            if ref == "D4": st, src = "PINS-VERIFIED", "KiCad SOT-553 land (DRL = SOT-5X3); pin map IO1=3 IO2=5 GND=4 NC=1,2 from TI TPD2E2U06 Pin Functions"
            if not Path(f"{SYS}/{lib}.pretty/{name}.kicad_mod").exists():
                raise SystemExit(f"missing footprint {cand} for {ref}")
        FP_ASSIGN[ref] = (fp, st, src)
_assign()

# ----------------------------------------------------------------- footprint writer
def fpfile(name, descr, pads, graphics, attr="smd", extra=""):
    t = [f'(footprint "{name}" (version 20241229) (generator "pcb001_footprints") (layer "F.Cu")',
         f'(descr "{descr}")', f'(attr {attr})', extra,
         '(property "Reference" "REF**" (at 0 -1 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))',
         f'(property "Value" "{name}" (at 0 1 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))']
    t += graphics + pads + [')']
    (LIBDIR / f"{name}.kicad_mod").write_text("\n".join(t) + "\n")

def rpad(num, x, y, w, h, layers='"F.Cu" "F.Mask" "F.Paste"', shape="rect", extra=""):
    return f'(pad "{num}" smd {shape} (at {x:.4f} {y:.4f}) (size {w:.4f} {h:.4f}) (layers {layers}){extra})'

def crt(x0, y0, x1, y1, layer="F.CrtYd", w=0.05, fill="no"):
    return f'(fp_rect (start {x0:.3f} {y0:.3f}) (end {x1:.3f} {y1:.3f}) (stroke (width {w}) (type solid)) (fill {fill}) (layer "{layer}"))'

def build_dsk():
    """PCB_003: TPS38-Q1 DSK0010C land (TI SNVSBI8E, 4225178/A Example Board Layout)."""
    m = ' (solder_mask_margin 0.05) (roundrect_rratio 0.2)'
    p = []
    for k in range(5):
        y = -1.0 + 0.5 * k
        p.append(rpad(k + 1, -1.15, y, 0.6, 0.25, shape="roundrect", extra=m))
        p.append(rpad(10 - k, 1.15, y, 0.6, 0.25, shape="roundrect", extra=m))
    p.append(rpad("EP", 0, 0, 1.2, 2.0, layers='"F.Cu" "F.Mask"', extra=" (solder_mask_margin 0.05)"))
    p.append('(pad "" smd rect (at 0 0) (size 1.13 1.79) (layers "F.Paste"))')
    g = [crt(-1.75, -1.55, 1.75, 1.55), crt(-1.25, -1.25, 1.25, 1.25, "F.Fab", 0.1),
         '(fp_line (start -0.8 -1.45) (end 0.8 -1.45) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))',
         '(fp_line (start -0.8 1.45) (end 0.8 1.45) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))',
         '(fp_circle (center -1.5 -1.45) (end -1.42 -1.45) (stroke (width 0.16) (type solid)) (fill yes) (layer "F.SilkS"))']
    fpfile("TI_DSK0010C_WSON-10-1EP_2.5x2.5mm_P0.5mm_EP1.2x2mm",
           "TI DSK0010C WSON-10 2.5x2.5 (TPS38-Q1 SNVSBI8E 4225178/A): pads 0.25x0.6 P0.5, centres +/-1.15 (2.3 c-c), EP 1.2x2.0 (NC, tied GND), paste EP 1.13x1.79", p, g)

def build_pj202():
    """PCB_003: Same Sky PJ-202AH from the KiCad PJ-102AH outline (same pin geometry) with the datasheet slots.
    Same Sky PJ-202AH datasheet 07/24/2025 p.2 Recommended PCB Layout: pin 1 and pin 2 6.00 apart, pin 3 centred
    and 4.70 off the 1-2 axis; slots 1.00 wide, pin 1 3.50 long, pins 2/3 3.00 long (1/2 across the 1-2 axis,
    3 along it); centre pin 2.0 mm. Annular ring 0.5 mm."""
    import re as _re
    src = open(f"{SYS}/Connector_BarrelJack.pretty/BarrelJack_CUI_PJ-102AH_Horizontal.kicad_mod").read()
    name = "BarrelJack_SameSky_PJ-202AH_Horizontal"
    src = src.replace('(footprint "BarrelJack_CUI_PJ-102AH_Horizontal"', f'(footprint "{name}"', 1)
    src = _re.sub(r'\(descr "[^"]*"\)', '(descr "Same Sky PJ-202AH DC jack, 2.0 mm pin, slots per datasheet 07/24/2025 (PCB_003)")', src, 1)
    # drop the round-hole pads (balanced-paren scan) and append slotted ones
    out, i = [], 0
    while True:
        k = src.find("(pad ", i)
        if k < 0:
            out.append(src[i:]); break
        out.append(src[i:k]); d = 0; j = k
        while True:
            if src[j] == "(": d += 1
            elif src[j] == ")":
                d -= 1
                if d == 0: break
            j += 1
        i = j + 1
    body = "".join(out).rstrip()
    assert body.endswith(")")
    pads = ['(pad "1" thru_hole oval (at 0 0) (size 4.5 2.0) (drill oval 3.5 1.0) (layers "*.Cu" "*.Mask"))',
            '(pad "2" thru_hole oval (at 0 6) (size 4.0 2.0) (drill oval 3.0 1.0) (layers "*.Cu" "*.Mask"))',
            '(pad "3" thru_hole oval (at 4.7 3) (size 2.0 4.0) (drill oval 1.0 3.0) (layers "*.Cu" "*.Mask"))']
    (LIBDIR / f"{name}.kicad_mod").write_text(body[:-1] + "\n" + "\n".join(pads) + "\n)\n")

def build_all():
    build_dsk()
    build_pj202()
    LIBDIR.mkdir(parents=True, exist_ok=True)
    rows = "ABCDEFGHJKLMNPR"
    balls = [l.strip() for l in open(Path(__file__).with_name("iwr6843_abl0161_balls.txt")) if l.strip() and not l.startswith("#")]
    pads = []
    for b in balls:
        i, c = rows.index(b[0]), int(b[1:])
        pads.append(f'(pad "{b}" smd circle (at {(c-8)*0.65:.3f} {(i-7)*0.65:.3f}) (size 0.32 0.32) (layers "F.Cu" "F.Mask" "F.Paste") (solder_mask_margin 0.05))')
    g = [crt(-5.45, -5.45, 5.45, 5.45), crt(-5.2, -5.2, 5.2, 5.2, "F.Fab", 0.1),
         '(fp_line (start -5.3 -4.3) (end -5.3 -5.3) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))',
         '(fp_line (start -5.3 -5.3) (end -4.3 -5.3) (stroke (width 0.12) (type solid)) (layer "F.SilkS"))',
         '(fp_circle (center -5.6 -5.6) (end -5.5 -5.6) (stroke (width 0.2) (type solid)) (fill yes) (layer "F.SilkS"))']
    fpfile("TI_ABL0161_FCBGA-161_10.4x10.4mm_P0.65mm", "TI IWR6843 ABL0161B FCBGA, 161 balls, 0.65 mm, 0.32 mm NSMD land (SWRS219F p.80). A1 top-left.", pads, g)
    # LP87524J RNF0026C (SNVSAW2B p.73). Pin 1 top-left; 1-8 left (top->bottom), 9-13 bottom, 14-21 right (bottom->top), 22-26 top (right->left)
    p = []
    for k, n in enumerate(range(2, 8)):            # left small pads
        p.append(rpad(n, -1.9, -1.25 + k*0.5, 0.6, 0.25, extra=" (roundrect_rratio 0.2)", shape="roundrect"))
    for k, n in enumerate(range(15, 21)):          # right small pads bottom->top
        p.append(rpad(n, 1.9, 1.25 - k*0.5, 0.6, 0.25, extra=" (roundrect_rratio 0.2)", shape="roundrect"))
    yc = (0.66 + 2.48) / 2
    for k, n in enumerate([9, 10, 11, 12, 13]):
        p.append(rpad(n, -1.0 + k*0.5, yc, 0.25, 1.82))
    for k, n in enumerate([26, 25, 24, 23, 22]):
        p.append(rpad(n, -1.0 + k*0.5, -yc, 0.25, 1.82))
    # L-shaped corner pads: vertical bar 0.35 x 0.825 + horizontal 0.775 x 0.4 (outer)
    for n, sx, sy in [(1, -1, -1), (21, 1, -1), (8, -1, 1), (14, 1, 1)]:
        p.append(rpad(n, sx*1.62, sy*2.135, 0.35, 0.87))
        p.append(rpad(n, sx*1.82, sy*1.90, 0.775, 0.40))
    p.append(rpad("EP", 0, 0, 2.24, 0.66))
    for x in (-0.87, 0.0, 0.87):
        p.append(f'(pad "EP" thru_hole circle (at {x:.3f} 0) (size 0.4 0.4) (drill 0.2) (layers "*.Cu"))')
    g = [crt(-2.5, -2.85, 2.5, 2.85), crt(-2.0, -2.25, 2.0, 2.25, "F.Fab", 0.1),
         '(fp_circle (center -2.45 -2.55) (end -2.35 -2.55) (stroke (width 0.2) (type solid)) (fill yes) (layer "F.SilkS"))']
    fpfile("Texas_RNF0026C_VQFN-HR-26_4x4.5mm_P0.5mm", "TI RNF0026C VQFN-HR-26 4.0x4.5 mm, land per SNVSAW2B 4223207/B example board layout; EP = pin 27 (thermal pad), 3 x 0.2 mm vias per TI drawing", p, g)
    # two-terminal inductors
    for name, d, w, h, x, bx, by in [("L_Murata_DFE252012F_2.5x2.0mm", "Murata DFE252012F Reference Specification J(E)TE243A-0017D-01 p.5 Recommended PCB pattern: 0.8 x 2.0 pads, gap 1.2, outer 2.8 (PCB_003). No copper/vias under the coil except the electrodes (spec Precautions 2a)", 0.8, 2.0, 1.0, 1.25, 1.0),
                                       ("L_Coilcraft_XGL4020_4.0x4.0mm", "Coilcraft XGL4020 recommended land, Doc 1529-3 rev 02/19/26: 0.98 x 3.40 pads, 2.37 mm pitch (pitch reading inferred)", 0.98, 3.40, 1.185, 2.0, 2.0),
                                       ("L_Bourns_SRP4021HMT_4.2x4.0mm", "Bourns SRP4021HMT recommended layout: 3.5 wide, 5.2 outer span, 2.2 gap", 1.5, 3.5, 1.85, 2.1, 2.0)]:
        fpfile(name, d, [rpad(1, -x, 0, w, h), rpad(2, x, 0, w, h)],
               [crt(-max(bx, x + w/2) - 0.25, -max(by, h/2) - 0.25, max(bx, x + w/2) + 0.25, max(by, h/2) + 0.25), crt(-bx, -by, bx, by, "F.Fab", 0.1)])
    # CP2105 QFN-24 (DS Rev 1.2 Tables 8/9): pins 1-6 left top->bottom, 7-12 bottom L->R, 13-18 right bottom->top, 19-24 top R->L
    p, c, mk = [], 3.95 / 2, " (solder_mask_margin 0.06)"
    for k in range(6):
        o = -1.25 + k * 0.5
        p.append(rpad(1 + k, -c, o, 0.70, 0.25, extra=mk)); p.append(rpad(7 + k, o, c, 0.25, 0.70, extra=mk))
        p.append(rpad(13 + k, c, -o, 0.70, 0.25, extra=mk)); p.append(rpad(19 + k, -o, -c, 0.25, 0.70, extra=mk))
    p.append(rpad("EP", 0, 0, 2.75, 2.75, '"F.Cu" "F.Mask"', extra=mk))
    for sx in (-0.65, 0.65):
        for sy in (-0.65, 0.65):
            p.append(rpad("", sx, sy, 1.10, 1.10, '"F.Paste"'))
    for vx, vy in ((0, -0.65), (0, 0.65), (-0.65, 0), (0.65, 0)):
        p.append(f'(pad "EP" thru_hole circle (at {vx} {vy}) (size 0.35 0.35) (drill 0.2) (layers "*.Cu"))')
    g = [crt(-2.6, -2.6, 2.6, 2.6), crt(-2.0, -2.0, 2.0, 2.0, "F.Fab", 0.1),
         '(fp_circle (center -2.55 -1.9) (end -2.45 -1.9) (stroke (width 0.2) (type solid)) (fill yes) (layer "F.SilkS"))']
    fpfile("SiliconLabs_QFN-24-1EP_4x4mm_P0.5mm_EP2.75x2.75mm", "CP2105 QFN-24 4x4 0.5 mm, Silicon Labs DS Rev 1.2 Table 9 land; EP paste 2x2 1.10 mm @ 1.30 mm (stencil 0.125 mm); 4 filled+capped EP vias in the paste streets", p, g)
    # Macronix USON-8 2x3 (ESTIMATED lands: datasheet gives outline only)
    p = []
    for k in range(4):
        p.append(rpad(1 + k, -1.35, -0.75 + 0.5 * k, 0.70, 0.25)); p.append(rpad(8 - k, 1.35, -0.75 + 0.5 * k, 0.70, 0.25))
    p.append(rpad("EP", 0, 0, 0.2, 1.6))
    g = [crt(-1.95, -1.25, 1.95, 1.25), crt(-1.5, -1.0, 1.5, 1.0, "F.Fab", 0.1),
         '(fp_text user "EST. LAND" (at 0 0 90) (layer "F.Fab") (effects (font (size 0.3 0.3) (thickness 0.05))))',
         '(fp_circle (center -1.9 -1.15) (end -1.8 -1.15) (stroke (width 0.2) (type solid)) (fill yes) (layer "F.SilkS"))']
    fpfile("Macronix_USON-8-1EP_2x3mm_P0.5mm_EP0.2x1.6mm_ESTIMATED", "ESTIMATED land (no Macronix land pattern in Rev 1.6): 0.25x0.70 pads, rows 2.70 c-c, EP 0.2x1.6; no vias/traces under EP. PARTS-1", p, g)
    # antennas
    NOP = '"F.Cu" "F.Mask"'
    for name, Ls, feed in [("ANT_RX6_CD009", RX_L, RX_FEED), ("ANT_TX4_CD005", TX_L, TX_FEED)]:
        rects, tot = column(Ls, feed)
        p = [rpad("FEED", 0, (y0 + y1)/2, w, abs(y1 - y0), NOP) for w, y0, y1 in rects]
        p.append(rpad("GND", 0.75, 0.35, 0.25, 0.25, NOP))
        m = PATCH_W/2 + 2.5
        g = [crt(-m, -tot - 2.5, m, 0, "F.Mask", 0.0, "yes"), crt(-PATCH_W/2 - 0.25, -tot - 0.25, PATCH_W/2 + 0.25, 0.6),
             f'(fp_text user "{name}" (at 0 {-tot-1.5:.2f} 0) (layer "F.Fab") (effects (font (size 0.6 0.6) (thickness 0.1))))']
        fpfile(name, f"60 GHz series-fed patch column, origin = GCPW end (feed reference plane), length {tot:.3f} mm; no mask over the column. GND pad = coplanar ground tie only",
               p, g, attr="smd exclude_from_pos_files exclude_from_bom")
    return

def build_coupons(lfeed_rx1):
    NOP = '"F.Cu" "F.Mask"'
    rects, tot = column(RX_L, RX_FEED)
    p = [rpad("P1", 0, (y0 + y1)/2, w, abs(y1 - y0), NOP) for w, y0, y1 in rects]
    p.append(rpad("P1", 0, lfeed_rx1/2, GCPW_W, lfeed_rx1, NOP))       # GCPW strip, same length as RF_RX1
    p.append(rpad("GND", 0.75, lfeed_rx1 - 0.15, 0.25, 0.25, NOP))
    m = PATCH_W/2 + 2.5
    g = [crt(-m, -tot - 2.5, m, 0, "F.Mask", 0.0, "yes"), crt(-PATCH_W/2 - 0.25, -tot - 0.25, PATCH_W/2 + 0.25, lfeed_rx1 + 0.3),
         crt(-1.2, 0, 1.2, lfeed_rx1, "F.Mask", 0.0, "yes")]
    fpfile("CPN_RX6_GSG", f"Coupon CPN1: RX6 column copy + {lfeed_rx1:.3f} mm GCPW (RF_RX1 feed length) + GSG 250 um launch at +y end", p, g, attr="smd exclude_from_pos_files exclude_from_bom")
    for L, nm in [(11.0, "CPN_THRU_GSG_11mm"), (21.0, "CPN_THRU_GSG_21mm")]:
        p = [rpad("P1", 0.15, 0, 0.3, GCPW_W, NOP), rpad("P2", L - 0.15, 0, 0.3, GCPW_W, NOP),
             rpad("GND", 0.15, 0.75, 0.25, 0.25, NOP)]
        g = [f'(fp_poly (pts (xy 0.3 {-GCPW_W/2}) (xy {L-0.3} {-GCPW_W/2}) (xy {L-0.3} {GCPW_W/2}) (xy 0.3 {GCPW_W/2})) (stroke (width 0) (type solid)) (fill yes) (layer "F.Cu"))',
             crt(-0.2, -1.2, L + 0.2, 1.2, "F.Mask", 0.0, "yes"), crt(-0.3, -1.3, L + 0.3, 1.3)]
        fpfile(nm, f"Coupon GCPW thru 0.218/0.100, length {L} mm incl. 2 x 0.5 mm launch, GSG 250 um", p, g, attr="smd exclude_from_pos_files exclude_from_bom", extra='(net_tie_pad_groups "P1,P2")')

if __name__ == "__main__":
    build_all()
    import csv
    comps, _ = NP.parse(); cm = {c["ref"]: c for c in comps}
    with open(NP.PRJ / "kicad" / "reports" / "footprint_verification.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["Ref", "MPN", "Netlist_candidate", "Assigned_footprint", "Status", "Source"])
        for k, v in FP_ASSIGN.items(): w.writerow([k, cm[k]["mpn"], cm[k]["fp_candidate"], v[0], v[1], v[2]])
