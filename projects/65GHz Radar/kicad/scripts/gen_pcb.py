#!/usr/bin/env python3
"""PCB_001: build kicad/pcb/radar65.kicad_pcb with the KiCad 10 pcbnew API.
Placement, RF feeds (GCPW + via fence, exact CD_009/EM_005 geometry), BGA fan-out (via-in-pad),
power/ground planes, antenna keep-outs, breakaway 60 GHz coupons. Signal routing is NOT complete
(see PCB_001 report). Units: mm. Board origin (100,100) top-left; y grows downwards."""
import json, math, sys
import pcbnew as P
import netparse as NP
import footprints as F

OUT = NP.PRJ / "kicad"
PCB = OUT / "pcb" / "radar65.kicad_pcb"
mm = P.FromMM
V2 = lambda x, y: P.VECTOR2I(mm(x), mm(y))
LIBPATH = {"radar65": str(F.LIBDIR)}

comps, _ = NP.parse()
CMP = {c["ref"]: c for c in comps}
paths = json.load(open(OUT / "scripts" / "sym_paths.json"))
sheet_uuid_names = {}

b = P.BOARD()
b.SetCopperLayerCount(6)
ds = b.GetDesignSettings()
L = dict(F=P.F_Cu, In1=P.In1_Cu, In2=P.In2_Cu, In3=P.In3_Cu, In4=P.In4_Cu, B=P.B_Cu)
for k, nm in [("In1", "L2_GND_RF"), ("In2", "L3_SIG_PWR"), ("In3", "L4_PWR"), ("In4", "L5_GND")]:
    b.SetLayerName(L[k], nm)
    b.SetLayerType(L[k], P.LT_POWER if "GND" in nm or nm == "L4_PWR" else P.LT_SIGNAL)

NETS = {}
def net(n):
    if n is None: return None
    if n not in NETS:
        ni = P.NETINFO_ITEM(b, n); b.Add(ni); NETS[n] = ni
    return NETS[n]

# ------------------------------------------------------------------ geometry constants
CX, CY = 122.0, 133.0
BX0, BY0, BX1, BY1 = 100.0, 100.0, 160.0, 150.0      # main board
TY0, TY1 = 153.0, 168.0                                # coupon tab
def ball_xy(ball):
    rows = "ABCDEFGHJKLMNPR"; i, c = rows.index(ball[0]), int(ball[1:])
    x, y = (c - 8) * 0.65, (i - 7) * 0.65
    return CX - y, CY + x            # U1 at 270 deg: local (x,y) -> (-y, x)

# ------------------------------------------------------------------ placement table
# ref: (x, y, rot, side)   side 'F' top, 'B' bottom
PL = {
 "U1": (CX, CY, 270, "F"),
 # USB / UART (top-left, outside 4.8 mm antenna component keep-out)
 "J1": (103.1, 107.5, 270, "F"), "D4": (109.3, 106.0, 90, "F"), "R1": (109.0, 109.6, 0, "F"), "R2": (109.0, 110.8, 0, "F"),
 "R3": (109.0, 103.0, 0, "F"), "C4": (109.6, 101.6, 0, "F"), "TP1": (110.4, 110.6, 0, 'F'),
 "U5": (104.0, 114.6, 0, 'F'), "R6": (108.6, 115.8, 90, 'F'), "R101": (109.8, 115.8, 90, "F"), "R44": (107.4, 115.8, 90, 'F'), "C80": (107.4, 113.4, 90, 'F'),
 "C81": (108.6, 113.4, 90, 'F'), "C82": (101.6, 112.2, 0, 'B'), "C83": (101.4, 117.6, 0, 'F'),
 "R40": (104.0, 110.6, 0, 'B'), "R41": (105.6, 110.6, 0, 'B'), "R42": (107.2, 110.6, 0, 'B'),
 # PMIC Buck2/Buck3 side (above U2)
 "U2": (108.0, 133.0, 0, "F"),
 "L3": (107.5, 125.0, 90, 'F'), "L4": (112.2, 125.0, 90, 'F'),
 "C22": (106.9, 119.3, 90, 'F'), "C24": (104.2, 120.0, 90, 'F'), "C26": (102.2, 127.6, 90, 'F'),
 "C28": (102.6, 121.0, 90, "B"), "R93": (102.6, 115.6, 90, "B"),
 "C23": (107.8, 124.7, 90, "B"), "C25": (114.0, 121.6, 0, 'F'),
 "C29": (111.0, 124.6, 90, "B"), "R94": (111.0, 119.2, 90, "B"),
 "R47": (108.6, 119.3, 90, 'F'), "R48": (103.8, 131.0, 90, 'F'), "TP5": (102.6, 136.6, 0, 'F'), "TP7": (113.9, 131.4, 0, 'F'),
 # PMIC Buck0/Buck1 side (below U2)
 "L1": (104.6, 139.6, 0, 'F'), "L2": (110.4, 139.6, 0, 'F'),
 "C20": (104.6, 142.4, 0, 'F'), "C21": (110.2, 142.4, 0, 'F'),
 "C79": (110.6, 144.4, 180, "B"), "R100": (110.6, 141.1, 0, "B"),
 "TP3": (102.6, 145.6, 0, 'F'), "TP4": (113.9, 137.4, 0, 'F'),
 # PMIC VIN decoupling + control
 "C10": (105.2, 131.0, 90, "B"), "C11": (108.0, 131.0, 90, "B"), "C12": (105.2, 135.0, 90, "B"), "C13": (108.0, 135.2, 90, "B"),
 "C14": (106.2, 129.15, 90, 'F'), "C15": (110.9, 129.45, 0, "F"), "C17": (106.3, 136.9, 90, 'F'), "C18": (109.7, 136.9, 90, 'F'),
 "C16": (111.0, 133.0, 90, 'F'),
 "R10": (104.9, 133.7, 90, 'F'), "R11": (103.8, 133.7, 90, 'F'), "R12": (101.6, 138.4, 90, 'B'), "R13": (102.8, 138.4, 90, 'B'),
 "R14": (104.0, 138.4, 90, 'B'), "J5": (151.2, 118.6, 0, 'F'),
 "TP10": (113.9, 134.4, 0, 'F'), "TP2": (126.0, 147.8, 0, 'F'),
 # input / protection (bottom-left)
 "J2": (146.3, 144.6, 90, 'F'), "D1": (141.6, 144.6, 0, 'F'), "F1": (134.6, 144.6, 180, 'F'), "D3": (130.6, 147.9, 0, 'F'),
 "C1": (138.4, 147.7, 0, 'F'), "C2": (134.6, 148.0, 0, 'F'), "C3": (130.0, 144.6, 90, 'F'), "TP13": (145.2, 140.4, 0, 'F'),
 # VDD_1V0_RF filter + bulk (bottom side under the RX feed corridor, L2 GND shields)
 "L5": (111.4, 118.8, 0, 'F'),
 "C27": (113.0, 114.0, 90, 'B'), "R98": (113.0, 106.9, 90, 'B'),
 "C33": (118.2, 114.0, 90, 'B'), "R97": (118.2, 106.9, 90, 'B'),
 "C42": (123.4, 114.0, 90, 'B'), "R95": (123.4, 106.9, 90, 'B'),
 "C43": (128.6, 114.0, 90, 'B'), "R96": (128.6, 106.9, 90, 'B'),
 "C44": (133.8, 114.0, 90, 'B'), "R99": (133.8, 106.9, 90, 'B'),
 "C30": (116.6, 121.2, 0, "B"), "C31": (120.0, 121.2, 0, "B"), "C32": (123.4, 121.2, 0, "B"), "TP6": (126.8, 121.2, 0, "B"),
 # VDD_1V8_RF filter (bottom-left of U1)
 "L6": (114.0, 128.6, 90, "B"), "C50": (117.0, 141.0, 0, "B"), "C51": (120.0, 141.0, 0, "B"), "C52": (114.2, 137.6, 90, 'B'),
 "TP8": (117.0, 144.6, 0, 'B'),
 # U1 local decoupling, bottom side under/around the BGA
 "C34": (121.35, 132.25, 90, 'B'), "C35": (122.65, 132.25, 90, 'B'), "C38": (125.9, 127.0, 90, 'B'), "C39": (125.25, 125.5, 90, 'B'),
 "C36": (122.0, 134.3, 90, 'B'), "C37": (124.6, 127.0, 90, 'B'), "C40": (126.55, 125.5, 90, 'B'), "C41": (124.0, 125.5, 90, 'B'),
 "C53": (120.4, 133.9, 90, 'B'), "C54": (123.6, 133.9, 90, 'B'), "C59": (115.9, 133.65, 0, 'B'), "C60": (115.9, 134.9, 0, 'B'),
 "C55": (124.6, 138.9, 0, 'B'), "C56": (125.9, 138.9, 0, 'B'), "C57": (127.2, 138.9, 0, 'B'), "C58": (115.9, 136.2, 0, 'B'),
 "C68": (120.6, 139.6, 90, 'F'), "C69": (122.0, 139.0, 90, 'F'), "C77": (118.1, 139.6, 90, 'F'), "C78": (119.35, 139.0, 90, 'F'),
 "C73": (123.3, 139.2, 90, 'F'), "C74": (116.2, 134.3, 0, 'F'),
 # clock / VCO (right of U1, below TX feeds)
 "FB3": (128.4, 135.6, 0, "F"), "C61": (130.6, 135.6, 0, "F"), "C62": (132.2, 135.6, 0, "F"), "C90": (134.2, 135.6, 0, "F"), "R90": (136.2, 135.6, 0, "F"),
 "FB4": (128.4, 137.4, 0, "F"), "C63": (130.6, 137.4, 0, "F"), "C64": (132.2, 137.4, 0, "F"), "C91": (134.2, 137.4, 0, "F"), "R91": (136.2, 137.4, 0, "F"),
 "C65": (128.0, 139.2, 0, "F"), "C66": (129.6, 139.2, 0, "F"), "C67": (131.2, 139.2, 0, "F"),
 "Y1": (129.0, 142.2, 0, 'F'), "C71": (125.8, 141.4, 90, 'F'), "C72": (125.8, 143.2, 90, 'F'), "TP12": (133.4, 140.4, 0, 'F'),
 # flash (below U1)
 "U3": (124.0, 142.4, 90, "B"), "R30": (120.0, 143.2, 90, "B"), "R31": (121.2, 143.2, 90, "B"), "R32": (122.4, 143.2, 90, "B"),
 "R33": (120.0, 145.4, 90, "B"), "R34": (121.2, 145.4, 90, "B"), "R35": (122.4, 145.4, 90, "B"), "R36": (126.4, 142.4, 90, "B"),
 "C75": (126.4, 144.6, 90, "B"), "C76": (124.0, 145.2, 0, "B"),
 # reset / boot / LEDs / headers (right strip, > 4.8 mm from TX columns)
 "J4": (155.0, 105.6, 0, "F"), "J3": (155.0, 119.6, 0, 'F'), "SW1": (154.5, 131.0, 0, 'F'),
 "R20": (139.6, 135.6, 90, 'F'), "C70": (140.8, 135.6, 90, 'F'), "R21": (142.0, 135.6, 90, 'F'), "R22": (143.2, 135.6, 90, 'F'),
 "R24": (144.4, 135.6, 90, 'F'), "R23": (145.6, 135.6, 90, 'F'), "D6": (145.6, 138.2, 90, 'F'), "R28": (147.2, 135.6, 90, 'F'), "D5": (147.2, 138.2, 90, 'F'),
 "R37": (148.8, 135.6, 90, 'F'), "R38": (150.0, 135.6, 90, 'F'), "R39": (151.2, 135.6, 90, 'F'),
 "R25": (148.8, 138.2, 90, 'F'), "R26": (150.0, 138.2, 90, 'F'), "R27": (151.2, 138.2, 90, 'F'),
 "TP9": (154.2, 135.4, 0, 'F'), "TP11": (157.4, 135.4, 0, 'F'), "TP0": (154.2, 138.6, 0, 'F'), "TP14": (157.4, 138.6, 0, 'F'), "TP15": (139.6, 139.6, 0, 'F'),
}

# ------------------------------------------------------------------ RF geometry
GW, GAP = F.GCPW_W, F.GCPW_GAP
Y1 = CY - 4.9
DY_OUT = 5.878                      # shallow diagonal for outer RX feeds (equal length, see report)
YG_RX = Y1 - DY_OUT - 0.5
RX_BALL = {"RX1": "M2", "RX2": "K2", "RX3": "H2", "RX4": "F2"}
RX_COLX = {"RX1": -3.603, "RX2": -1.201, "RX3": 1.201, "RX4": 3.603}
RXC = CX - 0.65                      # RX array centre (between K2 and H2)
TX_BALL = {"TX1": "B4", "TX2": "B6", "TX3": "B8"}
TXX0 = CX + 10.0
TX_COLX = {"TX1": TXX0, "TX2": TXX0 + 4.804, "TX3": TXX0 + 9.609}
YG_TX = {"TX1": CY - 4.0, "TX2": CY - 4.0 - 2.402, "TX3": CY - 4.0}
RF_PATHS = {}
for k, ball in RX_BALL.items():
    xb, yb = ball_xy(ball); xc = RXC + RX_COLX[k]
    if k in ("RX1", "RX4"):
        pts = [(xb, yb), (xb, Y1), (xc, Y1 - DY_OUT), (xc, YG_RX)]
    else:
        d = abs(xc - xb)
        pts = [(xb, yb), (xb, Y1 - DY_OUT + d), (xc, Y1 - DY_OUT), (xc, YG_RX)]
    RF_PATHS["RF_" + k] = pts
for k, ball in TX_BALL.items():
    xb, yb = ball_xy(ball); xc = TX_COLX[k]
    RF_PATHS["RF_" + k] = [(xb, yb), (xc - 0.5, yb), (xc, yb - 0.5), (xc, YG_TX[k])]
plen = lambda pts: sum(math.dist(pts[i], pts[i+1]) for i in range(len(pts) - 1))
RF_LEN = {n: plen(p) for n, p in RF_PATHS.items()}
ANT_POS = {f"ANT_{k}": (RXC + RX_COLX[k], YG_RX) for k in RX_BALL}
ANT_POS.update({f"ANT_{k}": (TX_COLX[k], YG_TX[k]) for k in TX_BALL})

# ------------------------------------------------------------------ footprints
F.build_coupons(RF_LEN["RF_RX1"])
import subprocess, re as _re
_nf = "/tmp/claude-1000/s/805633669552/scratchpad/pcb001_kicad.net"
subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadsexpr", "-o", _nf, str(OUT / "project" / "radar65.kicad_sch")], check=True, capture_output=True)
_t = open(_nf).read()
KNET, KFIELDS = {}, {}
for blk in _re.split(r"\n\t\t\(net\n", _t.split("(nets", 1)[1])[1:]:
    nm = _re.search(r'\(name "([^"]*)"\)', blk).group(1).lstrip("/")
    for r, pn in _re.findall(r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)', blk):
        KNET.setdefault(r, {})[pn] = nm
for blk in _re.split(r"\n\t\t\(comp\n", _t.split("(components", 1)[1].split("(libparts", 1)[0])[1:]:
    r = _re.search(r'\(ref "([^"]+)"\)', blk).group(1)
    KFIELDS[r] = dict(_re.findall(r'\(field\s*\(name "([^"]+)"\)\s*"((?:[^"\\]|\\.)*)"\)', blk))
FPS = {}
def load(ref):
    fpname = F.FP_ASSIGN[ref][0]
    lib, _, nm = fpname.partition(":")
    lp = LIBPATH.get(lib, f"{F.SYS}/{lib}.pretty")
    fp = P.FootprintLoad(lp, nm)
    if fp is None: raise SystemExit(f"cannot load {fpname}")
    fp.SetFPID(P.LIB_ID(lib, nm))
    return fp

COUPON_POS = {"CPN1": (109.0, 160.5, 270), "CPN2": (131.0, 157.6, 0), "CPN3": (131.0, 163.4, 0)}
for c in comps:
    ref = c["ref"]
    fp = load(ref)
    fp.SetReference(ref); fp.SetValue(c["value"])
    fp.SetPath(P.KIID_PATH(paths[ref]))
    b.Add(fp)
    if ref in ANT_POS:
        x, y = ANT_POS[ref]; rot, side = 0, "F"
    elif ref in COUPON_POS:
        x, y, rot = COUPON_POS[ref]; side = "F"
    else:
        if ref not in PL: raise SystemExit(f"no placement for {ref}")
        x, y, rot, side = PL[ref]
    fp.SetPosition(V2(x, y))
    fp.SetOrientationDegrees(rot)
    if side == "B": fp.Flip(V2(x, y), P.FLIP_DIRECTION_LEFT_RIGHT)
    if c["dnp"]: fp.SetDNP(True)
    pinnet = KNET.get(ref, {})
    fl = {"Manufacturer": c["manufacturer"], "MPN": c["mpn"], "Notes": c["note"]}
    if c["mpn_unverified"]: fl["MPN_status"] = "UNVERIFIED (netlist flag)"
    unv = [p for p, n_, u in c["pins"] if u]
    if unv: fl["UNVERIFIED_pins"] = " ".join(unv)
    for fk, fv in fl.items():
        fp.SetField(fk, fv); fp.GetField(fk).SetVisible(False)
    for pad in fp.Pads():
        n = pinnet.get(pad.GetNumber())
        if n: pad.SetNet(net(n))
    if F.FP_ASSIGN[ref][0].split(":")[1].startswith(("R_0402", "C_0402", "C_0603", "L_0603", "LED_0603", "R_1206", "C_0805", "C_1206")):
        fp.Reference().SetVisible(False)      # small passives: refdes on F.Fab/B.Fab assembly layer only
    FPS[ref] = fp
for fpd in F.FP_ASSIGN: assert fpd in FPS

# ------------------------------------------------------------------ helpers: tracks, vias, collision model
OBJ = []        # ("r", x0, y0, x1, y1, net, layers, pad) rect  |  ("c", x, y, r, net, layers, None) circle
def pad_obstacles():
    for fp in FPS.values():
        for pad in fp.Pads():
            bb = pad.GetBoundingBox()
            ls = {k for k, l in L.items() if pad.IsOnLayer(l)}
            if pad.GetAttribute() in (P.PAD_ATTRIB_PTH, P.PAD_ATTRIB_NPTH): ls = set(L)
            OBJ.append(("r", P.ToMM(bb.GetLeft()), P.ToMM(bb.GetTop()), P.ToMM(bb.GetRight()), P.ToMM(bb.GetBottom()), pad.GetNetname(), ls, pad))
def _d(o, x, y):
    if o[0] == "r":
        dx = max(o[1] - x, 0, x - o[3]); dy = max(o[2] - y, 0, y - o[4]); return math.hypot(dx, dy)
    return max(0.0, math.dist((x, y), (o[1], o[2])) - o[3])
def track(pts, w, layer, n):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        t = P.PCB_TRACK(b); t.SetStart(V2(x0, y0)); t.SetEnd(V2(x1, y1)); t.SetWidth(mm(w))
        t.SetLayer(L[layer]); t.SetNet(net(n)); b.Add(t)
        nseg = max(1, int(math.dist((x0, y0), (x1, y1)) / 0.05))
        for i in range(nseg + 1):
            OBJ.append(("c", x0 + (x1 - x0) * i / nseg, y0 + (y1 - y0) * i / nseg, w / 2, 0, n, {layer}, None))
def via(x, y, n, kind="through", d=0.4, drill=0.2):
    v = P.PCB_VIA(b); v.SetPosition(V2(x, y)); v.SetNet(net(n))
    if kind == "micro":
        v.SetViaType(P.VIATYPE_MICROVIA); v.SetLayerPair(L["F"], L["In1"]); d, drill = 0.25, 0.1
        ls = {"F", "In1"}
    else:
        v.SetViaType(P.VIATYPE_THROUGH); v.SetLayerPair(L["F"], L["B"]); ls = set(L)
    v.SetWidth(mm(d)); v.SetDrill(mm(drill)); b.Add(v)
    OBJ.append(("c", x, y, d / 2, 0, n, ls, "via"))
    return v
def free(x, y, r, n, ls, clr=0.1, ignore=(), isvia=True):
    for o in OBJ:
        if o[7] is not None and o[7] in ignore: continue
        if not (ls & o[6]): continue
        dist = _d(o, x, y) - r
        if isvia and o[0] == "r" and o[7] is not None and o[7].GetAttribute() in (P.PAD_ATTRIB_PTH, P.PAD_ATTRIB_NPTH):
            pc = o[7].GetPosition()
            if math.dist((x, y), (P.ToMM(pc.x), P.ToMM(pc.y))) < P.ToMM(o[7].GetDrillSize().x) / 2 + 0.1 + 0.25: return False
        if o[5] == n and n is not None:
            if isvia and o[7] == "via" and dist < 0.05: return False      # same-net via spacing
            continue
        if dist < clr: return False
    return True
def path_free(pts, w, n, layer, clr=0.15, ignore=()):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        k = max(1, int(math.dist((x0, y0), (x1, y1)) / 0.05))
        for i in range(k + 1):
            if not free(x0 + (x1 - x0) * i / k, y0 + (y1 - y0) * i / k, w / 2, n, {layer}, clr, ignore, isvia=False): return False
    return True
def inside_board(x, y, m=0.6):
    return (BX0 + m < x < BX1 - m and BY0 + m < y < BY1 - m) or (BX0 + m < x < BX1 - m and TY0 + m < y < TY1 - m)
def courtyard_bbox(fp):
    for lay in (P.F_CrtYd, P.B_CrtYd):
        cy = fp.GetCourtyard(lay)
        if cy.OutlineCount():
            bb = cy.BBox(); return [P.ToMM(bb.GetLeft()), P.ToMM(bb.GetTop()), P.ToMM(bb.GetRight()), P.ToMM(bb.GetBottom())]
    bb = fp.GetBoundingBox(False); return [P.ToMM(bb.GetLeft()), P.ToMM(bb.GetTop()), P.ToMM(bb.GetRight()), P.ToMM(bb.GetBottom())]

# ------------------------------------------------------------------ keep-out geometry (antenna copper-free regions on F.Cu)
M = F.PATCH_W / 2 + 2.5
rx_tot = F.column(F.RX_L, F.RX_FEED)[1]; tx_tot = F.column(F.TX_L, F.TX_FEED)[1]
RX_KO = [(RXC - 3.603 - M, YG_RX - rx_tot - 2.5), (RXC + 3.603 + M, YG_RX - rx_tot - 2.5), (RXC + 3.603 + M, YG_RX), (RXC - 3.603 - M, YG_RX)]
x2 = TX_COLX["TX2"]; nw = GW / 2 + GAP + F.GCPW_GW      # TX2 notch keeps the 0.8 mm coplanar grounds
TX_KO = [(TX_COLX["TX1"] - M, YG_TX["TX2"] - tx_tot - 2.5), (TX_COLX["TX3"] + M, YG_TX["TX2"] - tx_tot - 2.5),
         (TX_COLX["TX3"] + M, YG_TX["TX1"]), (x2 + nw, YG_TX["TX1"]), (x2 + nw, YG_TX["TX2"]), (x2 - nw, YG_TX["TX2"]),
         (x2 - nw, YG_TX["TX1"]), (TX_COLX["TX1"] - M, YG_TX["TX1"])]
def in_poly(x, y, poly):
    c = False
    for i in range(len(poly)):
        (x0, y0), (x1, y1) = poly[i], poly[i-1]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0: c = not c
    return c
def in_ko(x, y, m=0.3):
    return any(in_poly(x + dx, y + dy, p) for p in (RX_KO, TX_KO) for dx in (-m, 0, m) for dy in (-m, 0, m))


# ------------------------------------------------------------------ placement legaliser: spiral search for the nearest overlap-free spot
FIXED = {"U1", "U2", "J1", "J2", "J3", "J4", "J5", "SW1", "L1", "L2", "L3", "L4", "L5", "C17", "C18", "C14", "C15", "C23", "C22", "R47", "C21"} | set(ANT_POS) | set(COUPON_POS)
THT = {"J1", "J2", "J3", "J4", "J5", "U5"}
moved = {}
def ov(a, c, m=0.0):
    return min(a[2], c[2]) - max(a[0], c[0]) > -m and min(a[3], c[3]) - max(a[1], c[1]) > -m
placed = []      # (bbox, side) side in {"F","B","T"}
for r in FIXED:
    if r.startswith(("ANT", "CPN")): continue
    placed.append((courtyard_bbox(FPS[r]), "T" if r in THT else ("B" if FPS[r].IsFlipped() else "F")))
for n_, pts_ in RF_PATHS.items():
    for (xa, ya), (xb_, yb_) in zip(pts_, pts_[1:]):
        if abs(xa - xb_) > 0.01 and abs(ya - yb_) > 0.01:      # diagonal: cover with small boxes
            k_ = int(math.dist((xa, ya), (xb_, yb_)) / 0.3) + 1
            for i_ in range(k_ + 1):
                xm, ym = xa + (xb_ - xa) * i_ / k_, ya + (yb_ - ya) * i_ / k_
                placed.append(([xm - 1.1, ym - 1.1, xm + 1.1, ym + 1.1], "F"))
        else:
            placed.append(([min(xa, xb_) - 1.1, min(ya, yb_) - 1.1, max(xa, xb_) + 1.1, max(ya, yb_) + 1.1], "F"))
for pd in FPS["U1"].Pads():
    n_ = pd.GetNetname()
    if n_ and n_ != "GND" and not n_.startswith(("RF_", "unconnected-")):
        x_, y_ = P.ToMM(pd.GetPosition().x), P.ToMM(pd.GetPosition().y)
        placed.append(([x_ - 0.33, y_ - 0.33, x_ + 0.33, y_ + 0.33], "B"))
def area(r):
    bb = courtyard_bbox(FPS[r]); return (bb[2] - bb[0]) * (bb[3] - bb[1])
order = sorted([r for r in FPS if r not in FIXED], key=lambda r: -area(r))
spiral = [(0.0, 0.0)]
for k in range(1, 48):
    rad = 0.25 * k
    for a in range(0, 360, 15 if k < 12 else 8):
        spiral.append((rad * math.cos(math.radians(a)), rad * math.sin(math.radians(a))))
def ko_hit(bb, side="F"):
    if side == "B": return False      # bottom side under the arrays is shielded by L2
    xs = [bb[0], (bb[0] + bb[2]) / 2, bb[2]]; ys = [bb[1], (bb[1] + bb[3]) / 2, bb[3]]
    return any(in_ko(x, y, 0.5) for x in xs for y in ys)
for r in order:
    fp = FPS[r]; side = "T" if r in THT else ("B" if fp.IsFlipped() else "F")
    bb0 = courtyard_bbox(fp); p0 = fp.GetPosition(); x0, y0 = P.ToMM(p0.x), P.ToMM(p0.y)
    ok = False
    for dx, dy in spiral:
        bb = [bb0[0] + dx, bb0[1] + dy, bb0[2] + dx, bb0[3] + dy]
        if not (BX0 + 0.4 < bb[0] and bb[2] < BX1 - 0.4 and BY0 + 0.4 < bb[1] and bb[3] < BY1 - 0.4): continue
        if ko_hit(bb, side): continue
        if any(ov(bb, pb) for pb, ps in placed if ps in (side, "T") or side == "T"): continue
        if (dx, dy) != (0.0, 0.0):
            fp.SetPosition(V2(x0 + dx, y0 + dy)); moved[r] = (round(x0 + dx, 2), round(y0 + dy, 2))
        placed.append((bb, side)); ok = True; break
    if not ok:
        placed.append((bb0, side)); moved[r] = "NO-FREE-SPOT"
nudge_iters = 0
# orient U1 local decoupling so that pad 1 faces the ball it serves
_U1B = {}
for pd in FPS["U1"].Pads(): _U1B.setdefault(pd.GetNetname(), []).append((P.ToMM(pd.GetPosition().x), P.ToMM(pd.GetPosition().y)))
for r in ["C34", "C35", "C36", "C37", "C38", "C39", "C40", "C41", "C53", "C54", "C55", "C56", "C57", "C58", "C59", "C60", "C68", "C69", "C77", "C78", "C73", "C74"]:
    fp = FPS[r]; p1 = [pd for pd in fp.Pads() if pd.GetNetname() != "GND"][0]; p2 = [pd for pd in fp.Pads() if pd.GetNetname() == "GND"][0]
    q1 = (P.ToMM(p1.GetPosition().x), P.ToMM(p1.GetPosition().y)); q2 = (P.ToMM(p2.GetPosition().x), P.ToMM(p2.GetPosition().y))
    t = min(_U1B[p1.GetNetname()], key=lambda q: math.dist(q, q1))
    if math.dist(t, q2) < math.dist(t, q1): fp.SetOrientationDegrees(fp.GetOrientationDegrees() + 180)

# ------------------------------------------------------------------ RF routing (L1, GCPW) + via fence
pad_obstacles()
for n, pts in RF_PATHS.items():
    track(pts, GW, "F", n)
BGA_KEEP = lambda x, y: abs(x - CX) < 5.45 and abs(y - CY) < 5.45
fence = 0
def fence_along(pts, n, extra_keep=lambda x, y: False):
    global fence
    off = GW / 2 + GAP + F.FENCE_OFF + F.FENCE_D / 2              # 0.359 mm from line centre (emlib.gcpw_feed)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        Lg = math.dist((x0, y0), (x1, y1)); ux, uy = (x1 - x0) / Lg, (y1 - y0) / Lg; nx, ny = -uy, ux
        s = F.FENCE_PITCH / 2
        while s < Lg:
            px, py = x0 + ux * s, y0 + uy * s
            for sg in (-1, 1):
                vx, vy = px + sg * nx * off, py + sg * ny * off
                if BGA_KEEP(vx, vy) or in_ko(vx, vy, 0.15) or extra_keep(vx, vy): continue
                if free(vx, vy, 0.125, "GND", {"F", "In1"}, 0.1, isvia=True):
                    via(vx, vy, "GND", "micro"); fence += 1
            s += F.FENCE_PITCH
for n, pts in RF_PATHS.items():
    fence_along(pts, n)

# ------------------------------------------------------------------ BGA fan-out: via-in-pad (filled+capped, VIPPO)
U1 = FPS["U1"]; bga_stats = {"micro_gnd": 0, "through": 0}
for pad in U1.Pads():
    n = pad.GetNetname(); x, y = P.ToMM(pad.GetPosition().x), P.ToMM(pad.GetPosition().y)
    if not n or n.startswith(("RF_", "unconnected-")): continue
    if n == "GND":
        via(x, y, n, "micro"); bga_stats["micro_gnd"] += 1
    else:
        via(x, y, n, "through", 0.35, 0.2); bga_stats["through"] += 1

# ------------------------------------------------------------------ short 2-pin nets (dampers etc.): L-route on the parts' side
SHORT = {"VIN_BARREL": 1.0, "VIN_OR": 1.0, "N_D27": 1.0, "N_D28": 1.0, "N_D29": 1.0, "N_D33": 1.0, "N_D42": 1.0, "N_D43": 1.0, "N_D44": 1.0, "N_D79": 1.0,
         "N_DVCO": 0.3, "N_DCLK": 0.3, "N_LED5": 0.25, "N_LED6": 0.25, "FB_B2_S": 0.2}
routed_short, unrouted_short = [], []
xy = lambda pd: (P.ToMM(pd.GetPosition().x), P.ToMM(pd.GetPosition().y))
def try_route(a, c, w, n, lay, clr=0.16):
    (ax, ay), (cx_, cy_) = xy(a), xy(c)
    opts = [[(ax, ay), (cx_, cy_)]] if abs(ax - cx_) < 1e-3 or abs(ay - cy_) < 1e-3 else \
           [[(ax, ay), (ax, cy_), (cx_, cy_)], [(ax, ay), (cx_, ay), (cx_, cy_)]]
    for f_ in (0.25, 0.5, 0.75):
        ym = ay + (cy_ - ay) * f_; xm = ax + (cx_ - ax) * f_
        opts += [[(ax, ay), (ax, ym), (cx_, ym), (cx_, cy_)], [(ax, ay), (xm, ay), (xm, cy_), (cx_, cy_)]]
    for o in opts:
        if path_free(o, w, n, lay, clr, ignore=(a, c)):
            track(o, w, lay, n); return True
    return False
for n, w in SHORT.items():
    pads = [pd for fp in FPS.values() for pd in fp.Pads() if pd.GetNetname() == n and pd.GetAttribute() != P.PAD_ATTRIB_NPTH]
    if len(pads) < 2: continue
    pads.sort(key=lambda pd: xy(pd))
    ok = True
    for a, c in zip(pads, pads[1:]):
        lay = "B" if a.IsOnLayer(L["B"]) and c.IsOnLayer(L["B"]) else "F" if a.IsOnLayer(L["F"]) and c.IsOnLayer(L["F"]) else None
        if lay is None or not try_route(a, c, w, n, lay): ok = False
    (routed_short if ok else unrouted_short).append(n)

# ------------------------------------------------------------------ explicit PMIC routes (switch nodes, VIN pins to their caps, sense lines)
EXPL = [("U2", "25", "L3", "1", 0.3),
        ("U2", "26", "C14", "1", 0.2), ("U2", "22", "C15", "1", 0.2), ("U2", "9", "C17", "1", 0.2), ("U2", "13", "C18", "1", 0.2),
        ("L3", "2", "L5", "1", 1.0), ("L3", "2", "C22", "1", 0.8),
        ("U2", "18", "C16", "1", 0.25), ("U2", "11", "U2", "EP", 0.25), ("U2", "24", "U2", "EP", 0.25),
        ("U2", "21", "L4", "2", 0.15), ("U2", "8", "L1", "2", 0.15),
        ("U2", "2", "U2", "3", 0.15), ("U2", "3", "U2", "4", 0.15), ("U2", "15", "U2", "17", 0.15)]
expl_log = {}
def padof(r, num):
    for pd in FPS[r].Pads():
        if pd.GetNumber() == num and pd.GetAttribute() == P.PAD_ATTRIB_SMD: return pd
def route_via_y(a, c, w, n, ymids, lay="F", clr=0.16):
    (ax, ay), (cx_, cy_) = xy(a), xy(c)
    for ym in ymids:
        o = [(ax, ay), (ax, ym), (cx_, ym), (cx_, cy_)]
        if path_free(o, w, n, lay, clr, ignore=(a, c)):
            track(o, w, lay, n); return True
    return False
for (ra, pa, rb, pb, w, ys) in [("U2", "23", "L4", "1", 0.3, (128.3, 128.35, 128.25)), ("U2", "10", "L1", "1", 0.3, (138.0, 138.1, 138.2)),
                               ("U2", "12", "L2", "1", 0.3, (138.0, 138.1, 139.6))]:
    a, c = padof(ra, pa), padof(rb, pb)
    expl_log[f"{ra}.{pa}-{rb}.{pb}"] = route_via_y(a, c, w, a.GetNetname(), ys)
# PCB_002: FB_B1 Kelvin sense U2.14 -> C21 pad 1 (sense at C21 per schematic_design 2 / pdn.cir)
_a, _c = padof("U2", "14"), padof("C21", "1")
expl_log["U2.14-C21.1 (FB_B1 Kelvin)"] = route_via_y(_a, _c, 0.15, "VDD_1V2", [xy(_a)[1] + d for d in (0.0, 0.6, 1.2, 1.8, 2.4, 3.0, 3.6, 4.2, 4.8, 5.4)])
for ra, pa, rb, pb, w in EXPL:
    a, c = padof(ra, pa), padof(rb, pb)
    if a.GetNetname() != c.GetNetname():
        expl_log[f"{ra}.{pa}-{rb}.{pb}"] = "NET MISMATCH " + a.GetNetname() + "/" + c.GetNetname(); continue
    expl_log[f"{ra}.{pa}-{rb}.{pb}"] = try_route(a, c, w, a.GetNetname(), "F", 0.16)

# ------------------------------------------------------------------ U1 local decoupling: pad1 -> nearest same-net ball (pad/via), pad2 -> GND via
LOCAL = ["C34", "C35", "C36", "C37", "C38", "C39", "C40", "C41", "C53", "C54", "C55", "C56", "C57", "C58", "C59", "C60",
         "C68", "C69", "C77", "C78", "C73", "C74"]
U1BALLS = {}
for pd in FPS["U1"].Pads(): U1BALLS.setdefault(pd.GetNetname(), []).append((P.ToMM(pd.GetPosition().x), P.ToMM(pd.GetPosition().y)))
local_log = {}
ISTL = [(CX + (i + 0.5) * 0.65, CY + (j + 0.5) * 0.65) for i in range(-8, 8) for j in range(-8, 8)]
for ref in LOCAL:
    fp = FPS[ref]; lay = "F" if fp.GetLayer() == L["F"] else "B"
    p1 = [pd for pd in fp.Pads() if pd.GetNetname() != "GND"][0]; p2 = [pd for pd in fp.Pads() if pd.GetNetname() == "GND"][0]
    n = p1.GetNetname()
    tgt = min(U1BALLS[n], key=lambda q: math.dist(q, xy(p1)))
    (ax, ay), (bx_, by_) = xy(p1), tgt
    opts = [[(ax, ay), (bx_, by_)]] if abs(ax - bx_) < 0.05 or abs(ay - by_) < 0.05 else [[(ax, ay), (ax, by_), (bx_, by_)], [(ax, ay), (bx_, ay), (bx_, by_)]]
    tr = False
    for o in opts:
        if path_free(o, 0.2, n, lay, 0.12, ignore=(p1,)):
            track(o, 0.2, lay, n); tr = True; break
    gx, gy = xy(p2); done = False
    cands = sorted([q for q in ISTL if math.dist(q, (gx, gy)) < 1.4] +
                   [(gx + dx, gy + dy) for dx, dy in ((0, 0.62), (0, -0.62), (0.62, 0), (-0.62, 0), (0.5, 0.5), (-0.5, 0.5), (0.5, -0.5), (-0.5, -0.5))],
                   key=lambda q: math.dist(q, (gx, gy)))
    for vx, vy in cands:
        pth = [(gx, gy), (vx, gy), (vx, vy)] if abs(vx - gx) > 0.05 and abs(vy - gy) > 0.05 else [(gx, gy), (vx, vy)]
        if not in_ko(vx, vy) and free(vx, vy, 0.2, "GND", set(L), 0.12, ignore=(p2,)) and path_free(pth, 0.2, "GND", lay, 0.12, ignore=(p2,)):
            track(pth, 0.2, lay, "GND"); via(vx, vy, "GND"); done = True; break
    local_log[ref] = dict(net=n, ball_xy=tgt, track_to_ball=tr, gnd_via=done)

# ------------------------------------------------------------------ generic pad fan-out for power/ground pads of other parts
PLANE_NETS = {"GND", "VDD_1V0_RF", "VDD_1V2", "VB2_1V0", "VB3_1V8", "VDD_1V8_RF", "VDD_3V3", "VIN_5V"}
fan_ok, fan_fail = 0, []
for ref, fp in FPS.items():
    if ref == "U1" or ref.startswith(("ANT", "CPN")) or ref in LOCAL: continue
    lay = "F" if fp.GetLayer() == L["F"] else "B"
    for pad in fp.Pads():
        n = pad.GetNetname()
        if n not in PLANE_NETS or pad.GetAttribute() in (P.PAD_ATTRIB_PTH, P.PAD_ATTRIB_NPTH): continue
        if ref == "U2" and pad.GetNumber() in ("EP", "14"): continue      # PCB_002: U2.14 = FB_B1 Kelvin to C21 only
        px, py = xy(pad)
        fx, fy = P.ToMM(fp.GetPosition().x), P.ToMM(fp.GetPosition().y)
        bb = pad.GetBoundingBox(); hw, hh = P.ToMM(bb.GetWidth()) / 2, P.ToMM(bb.GetHeight()) / 2
        dx, dy = px - fx, py - fy
        if abs(dx) < 1e-3 and abs(dy) < 1e-3: dx = 1
        cands = []
        for ang in (0, 90, -90, 45, -45, 135, -135, 180):
            a = math.atan2(dy, dx) + math.radians(ang)
            ux, uy = math.cos(a), math.sin(a)
            for extra in (0.38, 0.6):
                reach = (abs(ux) * hw + abs(uy) * hh) + extra
                cands.append((px + ux * reach, py + uy * reach))
        big = max(hw, hh) > 0.6
        w = 0.4 if big else 0.25
        nv = 0
        for vx, vy in cands:
            if not inside_board(vx, vy) or in_ko(vx, vy) or BGA_KEEP(vx, vy): continue
            if free(vx, vy, 0.2, n, set(L), 0.15, ignore=(pad,)) and path_free([(px, py), (vx, vy)], w, n, lay, 0.15, ignore=(pad,)):
                track([(px, py), (vx, vy)], w, lay, n); via(vx, vy, n); fan_ok += 1; nv += 1
                if nv >= (2 if big else 1): break
        if not nv: fan_fail.append(f"{ref}.{pad.GetNumber()}({n})")
# PMIC thermal pad vias are part of the footprint (3 x 0.2 mm, TI drawing)

# ------------------------------------------------------------------ outline + breakaway coupon tab
def seg(x0, y0, x1, y1, layer=P.Edge_Cuts, w=0.1):
    s = P.PCB_SHAPE(b); s.SetShape(P.SHAPE_T_SEGMENT); s.SetStart(V2(x0, y0)); s.SetEnd(V2(x1, y1))
    s.SetLayer(layer); s.SetWidth(mm(w)); b.Add(s)
def rect(x0, y0, x1, y1, layer=P.Edge_Cuts, w=0.1, fill=False):
    s = P.PCB_SHAPE(b); s.SetShape(P.SHAPE_T_RECT); s.SetStart(V2(x0, y0)); s.SetEnd(V2(x1, y1))
    s.SetLayer(layer); s.SetWidth(mm(w)); s.SetFilled(fill); b.Add(s)
rect(BX0, BY0, BX1, TY1)
SLOTS = [(102.5, 117.5), (122.5, 137.5), (142.5, 157.5)]       # routed slots, bridges in between
for x0, x1 in SLOTS: rect(x0, BY1, x1, TY0)
bites = 0
for xa, xb in [(BX0, SLOTS[0][0]), (SLOTS[0][1], SLOTS[1][0]), (SLOTS[1][1], SLOTS[2][0]), (SLOTS[2][1], BX1)]:
    x = xa + 0.6
    while x < xb - 0.5:
        if abs(x - 120.0) < 0.9: x += 0.8; continue       # PCB_002: GND tie strip through the middle bridge
        for yy in (BY1 + 0.25, TY0 - 0.25):
            mb = P.FOOTPRINT(b); mb.SetReference("MB"); mb.SetPosition(V2(x, yy)); mb.Reference().SetVisible(False)
            mb.SetAttributes(P.FP_EXCLUDE_FROM_BOM | P.FP_EXCLUDE_FROM_POS_FILES | P.FP_BOARD_ONLY)
            pd = P.PAD(mb); pd.SetAttribute(P.PAD_ATTRIB_NPTH); pd.SetShape(P.PAD_SHAPE_CIRCLE)
            pd.SetSize(V2(0.5, 0.5)); pd.SetDrillSize(V2(0.5, 0.5)); ls_ = P.LSET.AllCuMask(); ls_.AddLayer(P.F_Mask); ls_.AddLayer(P.B_Mask); pd.SetLayerSet(ls_)
            pd.SetPosition(V2(x, yy)); mb.Add(pd); b.Add(mb); bites += 1
        x += 0.8
# PCB_002: coupon-tab GND tied to the main GND (L2 + L5 strips across the middle bridge; cut on break-off)
for lay_ in ("In1", "In4"):
    track([(120.0, 149.2), (120.0, 153.8)], 0.5, lay_, "GND")
tab_vias = 0
for vx_ in [104.0 + 3.0 * k for k in range(19)]:
    for vy_ in (153.9, 167.1):
        if free(vx_, vy_, 0.2, "GND", set(L), 0.2):
            via(vx_, vy_, "GND"); tab_vias += 1
# coupon fences (GCPW on the tab)
cp1 = COUPON_POS["CPN1"]
cpn1_line = [(cp1[0] - RF_LEN["RF_RX1"], cp1[1]), (cp1[0], cp1[1])]
fence_along(cpn1_line, "CPN1_P1")
for r, Lc in (("CPN2", 11.0), ("CPN3", 21.0)):
    x, y, _ = COUPON_POS[r]; fence_along([(x, y), (x + Lc, y)], r)

# ------------------------------------------------------------------ zones
def zone(pts, layer, n=None, prio=0, clr=0.15, rule=False, name=""):
    z = P.ZONE(b); z.SetLayer(L[layer] if isinstance(layer, str) else layer)
    ol = z.Outline(); ol.NewOutline()
    for x, y in pts: ol.Append(mm(x), mm(y))
    if rule:
        z.SetIsRuleArea(True); z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowVias(True)
        z.SetDoNotAllowTracks(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    else:
        z.SetNet(net(n)); z.SetAssignedPriority(prio); z.SetLocalClearance(mm(clr)); z.SetMinThickness(mm(0.1))
        z.SetPadConnection(P.ZONE_CONNECTION_FULL); z.SetIslandRemovalMode(P.ISLAND_REMOVAL_MODE_ALWAYS)
        z.SetThermalReliefGap(mm(0.2)); z.SetThermalReliefSpokeWidth(mm(0.3))
    if name: z.SetZoneName(name)
    b.Add(z); return z
BOARD_POLY = [(BX0 + 0.3, BY0 + 0.3), (BX1 - 0.3, BY0 + 0.3), (BX1 - 0.3, BY1 - 0.3), (BX0 + 0.3, BY1 - 0.3)]
TAB_POLY = [(BX0 + 0.3, TY0 + 0.3), (BX1 - 0.3, TY0 + 0.3), (BX1 - 0.3, TY1 - 0.3), (BX0 + 0.3, TY1 - 0.3)]
for poly in (BOARD_POLY, TAB_POLY):
    zone(poly, "In1", "GND", 0, 0.15, name="L2_GND_solid")
    zone(poly, "In4", "GND", 0, 0.15, name="L5_GND_solid")
    zone(poly, "F", "GND", 0, GAP, name="L1_GND_coplanar")
zone(BOARD_POLY, "B", "GND", 0, 0.2, name="L6_GND_pour")
for ko in (RX_KO, TX_KO):
    zone(ko, "F", rule=True, name="ANT_KEEPOUT_L1")
# coupon antenna keep-out
cpx, cpy = cp1[0], cp1[1]
zone([(cpx, cpy - M), (cpx + rx_tot + 2.5, cpy - M), (cpx + rx_tot + 2.5, cpy + M), (cpx, cpy + M)], "F", rule=True, name="CPN1_KEEPOUT_L1")
# L4 (In3) power planes
zone([(111.3, 104.0), (136.8, 104.0), (136.8, 131.45), (119.4, 131.45), (119.4, 130.6), (111.3, 130.6)], "In3", "VDD_1V0_RF", 3, 0.2, name="L4_VDD_1V0_RF")
zone([(100.6, 117.6), (110.6, 117.6), (110.6, 131.2), (100.6, 131.2)], "In3", "VB2_1V0", 4, 0.2, name="L4_VB2_1V0")
zone([(112.5, 116.6), (114.3, 116.6), (114.3, 121.0), (112.5, 121.0)], "F", "VDD_1V0_RF", 5, 0.2, name="L1_VDD_1V0_RF_L5out")
zone([(105.4, 117.6), (110.7, 117.6), (110.7, 123.9), (105.4, 123.9)], "F", "VB2_1V0", 5, 0.2, name="L1_VB2_1V0_L3_L5")
# LC-1 via arrays: L5 output into L4 VDD_1V0_RF, L3/L5 input into L4 VB2_1V0 (checked against existing copper)
lc1_vias = {"VDD_1V0_RF": 0, "VB2_1V0": 0}
for n_, xs_, ys_ in (("VDD_1V0_RF", (112.9, 113.7), (116.9, 117.6, 120.0, 120.7)), ("VB2_1V0", (105.9, 106.6, 109.3, 110.1), (118.0, 123.4))):
    for vx in xs_:
        for vy in ys_:
            if free(vx, vy, 0.2, n_, set(L), 0.16):
                via(vx, vy, n_); lc1_vias[n_] += 1
# PCB_002 (LC-1): VIPPO via-in-pad in L5 pads 1/2 and L3 pad 2 (filled + capped, same process as U1), denser L5-output array
for ref_, num_ in (("L5", "1"), ("L5", "2"), ("L3", "2")):
    pd_ = padof(ref_, num_); px_, py_ = xy(pd_); n_ = pd_.GetNetname()
    sz_ = pd_.GetBoundingBox(); hw_, hh_ = P.ToMM(sz_.GetWidth()) / 2, P.ToMM(sz_.GetHeight()) / 2
    offs = [(0, d) for d in (-1.2, -0.6, 0, 0.6, 1.2)] if hh_ > hw_ else [(d, 0) for d in (-0.8, -0.2, 0.4)] + [(d, -0.5) for d in (-0.5, 0.1, 0.7)]
    for dx_, dy_ in offs:
        if free(px_ + dx_, py_ + dy_, 0.2, n_, set(L), 0.16):
            via(px_ + dx_, py_ + dy_, n_); lc1_vias[n_ + "_in_pad"] = lc1_vias.get(n_ + "_in_pad", 0) + 1
for vx in (113.15, 113.75):
    for vy in (117.0, 117.6, 118.2, 118.8, 119.4, 120.0, 120.6):
        if free(vx, vy, 0.2, "VDD_1V0_RF", set(L), 0.16):
            via(vx, vy, "VDD_1V0_RF"); lc1_vias["VDD_1V0_RF"] += 1
zone([(100.6, 131.7), (119.0, 131.7), (119.0, 131.9), (127.4, 131.9), (127.4, 140.2), (115.0, 140.2), (115.0, 146.0), (100.6, 146.0)], "In3", "VDD_1V2", 1, 0.2, name="L4_VDD_1V2")
zone([(100.6, 146.4), (137.0, 146.4), (137.0, 149.7), (100.6, 149.7)], "In3", "VIN_5V", 1, 0.2, name="L4_VIN_5V")
# L3 (In2): 1V8 RF, VB3, 3V3, VIN_5V
zone([(113.0, 126.0), (127.6, 126.0), (127.6, 142.0), (113.0, 142.0)], "In2", "VDD_1V8_RF", 3, 0.2, name="L3_VDD_1V8_RF")
zone([(107.0, 116.0), (114.0, 116.0), (114.0, 128.4), (107.0, 128.4)], "In2", "VB3_1V8", 2, 0.2, name="L3_VB3_1V8")
zone([(100.6, 128.8), (112.6, 128.8), (112.6, 137.0), (103.0, 137.0), (103.0, 149.4), (100.6, 149.4)], "In2", "VIN_5V", 2, 0.2, name="L3_VIN_5V_PMIC")
# PCB_002 (LC-1): VDD_1V0_RF in parallel on L3 (In2) and an enlarged L6 (B.Cu) area, plus stitching vias (see pdn_extract.py)
zone([(114.0, 116.2), (127.6, 116.2), (127.6, 131.45), (114.0, 131.45)], "B", "VDD_1V0_RF", 2, 0.2, name="L6_VDD_1V0_RF")
zone([(114.3, 104.0), (136.8, 104.0), (136.8, 130.55), (122.9, 130.55), (122.9, 131.35), (121.1, 131.35), (121.1, 130.55),
      (118.0, 130.55), (118.0, 122.8), (114.3, 122.8)], "In2", "VDD_1V0_RF", 4, 0.2, name="L3_VDD_1V0_RF")
RFSEG = [(pa_, pb_) for pts_ in RF_PATHS.values() for pa_, pb_ in zip(pts_, pts_[1:])]
def rf_dist(x, y):
    best = 99.0
    for (xa, ya), (xb, yb) in RFSEG:
        dx, dy = xb - xa, yb - ya; t_ = max(0.0, min(1.0, ((x - xa) * dx + (y - ya) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(x - xa - t_ * dx, y - ya - t_ * dy))
    return best
stitch = {"VDD_1V0_RF": 0, "VDD_1V2": 0}
for n_, (xa_, ya_, xb_, yb_), stp in (("VDD_1V0_RF", (113.0, 116.4, 127.4, 131.3), 0.8), ("VDD_1V2", (111.5, 131.9, 127.2, 145.8), 0.8)):
    yy_ = ya_
    while yy_ <= yb_:
        xx_ = xa_
        while xx_ <= xb_:
            if not in_ko(xx_, yy_, 0.4) and not BGA_KEEP(xx_, yy_) and rf_dist(xx_, yy_) > 1.25 and free(xx_, yy_, 0.2, n_, set(L), 0.2):
                via(xx_, yy_, n_); stitch[n_] += 1
            xx_ += stp
        yy_ += stp

for yy in (147.2, 148.4):
    via(101.8, yy, "VIN_5V")      # stitch L3 / L4 VIN_5V regions
zone([(100.6, 100.6), (159.4, 100.6), (159.4, 149.4), (100.6, 149.4)], "In2", "VDD_3V3", 0, 0.2, name="L3_VDD_3V3")

# ------------------------------------------------------------------ PCB_002: D1 (PMEG3050EP) cathode thermal copper, ~6 cm2 (C-2.2 / PWR-2)
# Nexperia rates RthJA with a 6 cm2 cathode pad on single-sided FR-4; here the cathode net VIN_OR gets copper on
# L1 + L3 + L6, joined by a through-via array at the cathode pad. Areas are reported from the filled zones.
d1k = [pd for pd in FPS["D1"].Pads() if pd.GetNetname() == "VIN_OR"][0]
d1x, d1y = xy(d1k)
zone([(136.9, 140.8), (144.4, 140.8), (144.4, 149.4), (136.9, 149.4)], "F", "VIN_OR", 6, 0.2, name="L1_VIN_OR_D1_thermal")
zone([(129.5, 140.6), (159.4, 140.6), (159.4, 149.4), (129.5, 149.4)], "In2", "VIN_OR", 6, 0.25, name="L3_VIN_OR_D1_thermal")
zone([(129.5, 140.6), (159.4, 140.6), (159.4, 149.4), (129.5, 149.4)], "B", "VIN_OR", 6, 0.25, name="L6_VIN_OR_D1_thermal")
d1_vias = 0
for vx_ in (d1x - 1.6, d1x - 0.8, d1x, d1x + 0.8):
    for vy_ in (d1y - 2.0, d1y + 2.0, d1y + 2.8, d1y - 2.8):
        if inside_board(vx_, vy_) and free(vx_, vy_, 0.2, "VIN_OR", set(L), 0.2):
            via(vx_, vy_, "VIN_OR"); d1_vias += 1

# board-level mask openings over RF feed corridors (EM model: no solder mask)
rect(RXC - 3.603 - 1.2, YG_RX, RXC + 3.603 + 1.2, CY - 5.0, P.F_Mask, 0, True)
rect(CX + 5.0, CY - 3.4, TX_COLX["TX3"] + 1.2, CY + 0.7, P.F_Mask, 0, True)
for k in TX_BALL: rect(TX_COLX[k] - 1.2, YG_TX[k], TX_COLX[k] + 1.2, CY - 2.0, P.F_Mask, 0, True)

# fab/silk annotations
def text(s, x, y, layer=P.F_SilkS, size=0.8):
    t = P.PCB_TEXT(b); t.SetText(s); t.SetPosition(V2(x, y)); t.SetLayer(layer)
    t.SetTextSize(V2(size, size)); t.SetTextThickness(mm(size * 0.15)); b.Add(t)
text("65GHz Radar rev 0.5-draft PCB_002", 140.0, 148.6)
text("BREAKAWAY 60 GHz COUPONS CPN1-3", 140.0, 166.6)
text("U1 ABL0161: VIPPO via-in-pad, filled+capped; microvias L1-L2 0.10/0.25 mm", 130.0, 101.5, P.Cmts_User, 0.6)

filler = P.ZONE_FILLER(b)
filler.Fill(b.Zones())
P.SaveBoard(str(PCB), b)
json.dump(dict(rf_len=RF_LEN, rf_paths=RF_PATHS, fence=fence, bga=bga_stats, fan_ok=fan_ok, fan_fail=fan_fail, routed_short=routed_short, lc1_vias=lc1_vias, explicit=expl_log, unrouted_short=unrouted_short, tab_vias=tab_vias, d1_vias=d1_vias, pdn_stitch=stitch, local=local_log, moved=moved, nudge_iters=nudge_iters, bites=bites,
               yg_rx=YG_RX, yg_tx=YG_TX, ant_pos=ANT_POS, rx_ko=RX_KO, tx_ko=TX_KO),
          open(OUT / "reports" / "pcb_build_log.json", "w"), indent=1)
print("saved", PCB, "fence", fence, "bga", bga_stats, "fan ok", fan_ok, "fail", len(fan_fail))
print({k: round(v, 4) for k, v in RF_LEN.items()})
