"""PCB_003 shared helpers: board load/save, KiCad-netlist pad nets, track/via helpers. Units mm."""
import gc, json, re, subprocess, sys, tempfile
gc.disable()   # SWIG wrappers of items removed from the board crash the cyclic GC (KiCad 10.0.8); scripts are short-lived
from pathlib import Path
import pcbnew as P

HERE = Path(__file__).resolve().parent
K = HERE.parents[1]                      # .../kicad
sys.path.insert(0, str(K / "scripts"))
import netparse as NP                     # noqa: E402
import footprints as F                    # noqa: E402

PCB = K / "pcb" / "radar65.kicad_pcb"
SCH = K / "project" / "radar65.kicad_sch"
mm = P.FromMM
V2 = lambda x, y: P.VECTOR2I(mm(x), mm(y))
LAY = dict(F=P.F_Cu, In1=P.In1_Cu, In2=P.In2_Cu, In3=P.In3_Cu, In4=P.In4_Cu, B=P.B_Cu)


def load():
    return P.LoadBoard(str(PCB))


def save(b):
    b.Save(str(PCB))


def knet():
    """ref -> {pad: net} from the KiCad schematic netlist (same source gen_pcb.py uses)."""
    out = tempfile.mktemp(suffix=".net")
    subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadsexpr", "-o", out, str(SCH)],
                   check=True, capture_output=True)
    t = open(out).read()
    kn = {}
    for blk in re.split(r"\n\t\t\(net\n", t.split("(nets", 1)[1])[1:]:
        nm = re.search(r'\(name "([^"]*)"\)', blk).group(1).lstrip("/")
        for r, pn in re.findall(r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)', blk):
            kn.setdefault(r, {})[pn] = nm
    return kn


def net(b, name):
    ni = b.FindNet(name)
    if ni is None:
        ni = P.NETINFO_ITEM(b, name)
        b.Add(ni)
    return ni


def track(b, pts, w, layer, netname):
    n = net(b, netname)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        t = P.PCB_TRACK(b)
        t.SetStart(V2(x0, y0)); t.SetEnd(V2(x1, y1)); t.SetWidth(mm(w))
        t.SetLayer(LAY[layer]); t.SetNet(n); b.Add(t)


def via(b, x, y, netname, d=0.45, drill=0.2):
    v = P.PCB_VIA(b)
    v.SetPosition(V2(x, y)); v.SetDrill(mm(drill)); v.SetWidth(mm(d))
    v.SetLayerPair(P.F_Cu, P.B_Cu); v.SetViaType(P.VIATYPE_THROUGH)
    v.SetNet(net(b, netname)); b.Add(v)
    return v


def fpref(b, ref):
    """footprint by reference (BOARD.FindFootprintByReference returns an uncast SwigPyObject after deletions)"""
    for f in b.GetFootprints():
        if f.GetReference() == ref:
            return f
    return None


def pad_xy(b, ref, pad):
    fp = fpref(b, ref)
    for p in fp.Pads():
        if p.GetNumber() == pad:
            c = p.GetPosition(); return P.ToMM(c.x), P.ToMM(c.y)
    raise KeyError((ref, pad))


TAG = "pcb003"   # every PCB_003 track/via is put in a group named pcb003:<step> so re-runs can delete it first


def clear_group(b, name):
    for g in list(b.Groups()):
        if g.GetName() == name:
            ids = {it.m_Uuid.AsString() for it in g.GetItems()}
            g.RemoveAll()
            b.Remove(g)
            for it in list(b.GetTracks()) + list(b.Zones()) + list(b.GetDrawings()):
                if it.m_Uuid.AsString() in ids:
                    b.Delete(it)   # b.Remove() breaks SWIG type casts afterwards (KiCad 10.0.8)


def group(b, name, items):
    g = P.PCB_GROUP(b); g.SetName(name); b.Add(g)
    for it in items:
        g.AddItem(it)
    return g


class Collect:
    """Context: everything added to the board inside is put in group `name` (old group removed first)."""
    def __init__(self, b, name):
        self.b, self.name = b, name

    def __enter__(self):
        clear_group(self.b, self.name)
        self.before = {id(x) for x in self._all()}
        self.ids = {x.m_Uuid.AsString() for x in self._all()}
        return self

    def _all(self):
        return list(self.b.GetTracks()) + list(self.b.GetDrawings()) + list(self.b.Zones())

    def __exit__(self, *a):
        new = [x for x in self._all() if x.m_Uuid.AsString() not in self.ids]
        if new:
            group(self.b, self.name, new)
