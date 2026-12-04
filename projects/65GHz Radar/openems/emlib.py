# -*- coding: utf-8 -*-
"""
EM_001 shared builder for 65GHz Radar rev 0.3 (pre-G3 exploratory) openEMS runs.

Units: mm (DeltaUnit 1e-3). Coordinates: top copper at z = h, L2 ground at z = 0.
Column axis = y (feed enters from -y). Patch resonant length L along y,
width W along x. E-plane = yz (elevation), H-plane = xz (azimuth).
"""
import os, json, time, shutil
import numpy as np
from CSXCAD import ContinuousStructure
from openEMS import openEMS
from openEMS.physical_constants import C0, EPS0

OPENEMS_VERSION = None
try:
    import openEMS as _o
    from importlib.metadata import version as _v
    OPENEMS_VERSION = _v('openEMS')
except Exception:
    OPENEMS_VERSION = 'unknown'

HERE = os.path.dirname(os.path.abspath(__file__))

# ---- substrate / metal defaults (handoff b) ----
SUB = dict(h=0.102, er=3.48, tand=0.0037, f_tand=62.4e9)
SIGMA_CU = 5.8e7
# Hammerstad roughness, Rq = 0.5 um [U, LoPro value not supplied by fab]; at 62.4 GHz
# skin depth 0.264 um -> K = 1 + 2/pi*atan(1.4*(Rq/d)^2) = 1.87 ; sigma_eff = sigma/K^2
def sigma_rough(f=62.4e9, rq=0.5e-6):
    d = 1/np.sqrt(np.pi*f*4e-7*np.pi*SIGMA_CU)
    K = 1 + 2/np.pi*np.arctan(1.4*(rq/d)**2)
    return SIGMA_CU/K**2, K

F0, FC = 62e9, 5e9          # Gauss excitation 57-67 GHz (20 dB corners)
FMAX = F0 + FC


class Model:
    def __init__(self, name, sub=None, metal='pec', fine=0.02, edge=0.05, board_res=0.083,
                 air_res=0.2, nz_sub=4, end_db=-40, nrts=300000, sigma=None):
        self.name = name
        self.sub = dict(SUB); self.sub.update(sub or {})
        self.metal = metal; self.sigma = sigma
        self.fine, self.edge, self.board_res, self.air_res = fine, edge, board_res, air_res
        self.nz_sub = nz_sub
        self.end_db = end_db; self.nrts = nrts
        self.rects = []      # (x0,x1,y0,y1, res)
        self.vias = []       # (x0,x1,y0,y1)
        self.ports = []
        self.FDTD = openEMS(NrTS=nrts, EndCriteria=10**(end_db/10.0))
        self.FDTD.SetGaussExcite(F0, FC)
        self.CSX = ContinuousStructure()
        self.FDTD.SetCSX(self.CSX)
        self.mesh = self.CSX.GetGrid(); self.mesh.SetDeltaUnit(1e-3)
        self.FDTD.SetBoundaryCond(['PML_8']*6)   # must be set before CreateNF2FFBox
        h = self.sub['h']
        kappa = 2*np.pi*self.sub['f_tand']*EPS0*self.sub['er']*self.sub['tand']
        self.subst = self.CSX.AddMaterial('sub', epsilon=self.sub['er'], kappa=kappa)
        if metal == 'pec':
            self.top = self.CSX.AddMetal('top'); self.gnd = self.CSX.AddMetal('gnd')
        else:
            s = sigma or SIGMA_CU
            self.top = self.CSX.AddConductingSheet('top', conductivity=s, thickness=18e-6)
            self.gnd = self.CSX.AddConductingSheet('gnd', conductivity=s, thickness=18e-6)
        self.viam = self.CSX.AddMetal('via')
        self.xl, self.yl = [], []   # fine lines

    # --- geometry ---
    def rect(self, x0, x1, y0, y1, res=None, port=False):
        x0, x1 = min(x0, x1), max(x0, x1); y0, y1 = min(y0, y1), max(y0, y1)
        self.rects.append((x0, x1, y0, y1))
        if not port:
            self.top.AddBox([x0, y0, self.sub['h']], [x1, y1, self.sub['h']], priority=10)
        r = res or self.edge
        for a, b, L in ((x0, x1, self.xl), (y0, y1, self.yl)):
            # thirds rule: 1/3 inside, 2/3 outside
            L += [a - 2*r/3, b + 2*r/3]
            if b - a < 0.6:   # narrow: fill uniformly between the thirds lines
                n = max(1, int(np.ceil((b - a - 2*r/3)/r)))
                L += list(np.linspace(a + r/3, b - r/3, n+1))
            else:
                L += [a + r/3, a + 4*r/3, b - r/3, b - 4*r/3]

    def via(self, xc, yc, d=0.1):
        self.viam.AddBox([xc-d/2, yc-d/2, 0], [xc+d/2, yc+d/2, self.sub['h']], priority=20)

    def board(self, x0, x1, y0, y1):
        self.bx = (x0, x1); self.by = (y0, y1)
        h = self.sub['h']
        self.subst.AddBox([x0, y0, 0], [x1, y1, h], priority=0)
        self.gnd.AddBox([x0, y0, 0], [x1, y1, 0], priority=10)

    def gcpw_feed(self, y0, y1, W=0.218, gap=0.100, gw=0.8, via_pitch=0.3, via_d=0.1, via_off=0.1,
                  port_len=None, port_nr=1, excite=1, direction=+1):
        """Grounded CPW from y0 to y1 (signal centred x=0). If port_len, an MSL-type port
        (strip to L2) is placed at y0 over port_len. Coplanar grounds + via fence."""
        h = self.sub['h']
        for s in (-1, 1):
            xa = s*(W/2+gap); xb = s*(W/2+gap+gw)
            self.rect(xa, xb, y0, y1, res=self.fine)
            xv = s*(W/2+gap+via_off+via_d/2)
            for yv in np.arange(min(y0, y1)+via_pitch/2, max(y0, y1)-via_d/2, via_pitch):
                self.via(xv, yv, via_d)
        return self.strip_feed(y0, y1, W, port_len, port_nr, excite)

    def strip_feed(self, y0, y1, W, port_len=None, port_nr=1, excite=1):
        h = self.sub['h']
        if port_len is None:
            self.rect(-W/2, W/2, y0, y1, res=self.fine); return None
        d = np.sign(y1-y0)
        yp = y0 + d*port_len
        self.rect(-W/2, W/2, y0, y1, res=self.fine, port=True)
        self.top.AddBox([-W/2, yp, h], [W/2, y1, h], priority=10)
        self.port_spec = dict(nr=port_nr, start=[-W/2, y0, h], stop=[W/2, yp, 0], excite=excite)
        self.ports.append(self.port_spec)
        return self.port_spec

    # --- mesh / run ---
    def build_mesh(self, dom, pml=8, extra_x=(), extra_y=()):
        """dom = (x0,x1,y0,y1,z0,z1) including PML cells region."""
        m = self.mesh; h = self.sub['h']
        x0, x1, y0, y1, z0, z1 = dom
        self.dom = dom
        bx, by = self.bx, self.by
        for d, L, b, ex in (('x', self.xl, bx, extra_x), ('y', self.yl, by, extra_y)):
            lo, hi = (x0, x1) if d == 'x' else (y0, y1)
            pts = merge_lines([p for p in L if lo <= p <= hi] + list(ex) + list(b), self.fine*0.6)
            m.AddLine(d, pts)
            m.SmoothMeshLines(d, self.board_res, 1.4)
            m.AddLine(d, [lo, hi])
            m.SmoothMeshLines(d, self.air_res, 1.4)
            l = grade(merge_lines(m.GetLines(d), self.fine*0.6), 1.5)
            m.SetLines(d, l)
        m.AddLine('z', np.linspace(0, h, self.nz_sub+1))
        m.AddLine('z', [z0, z1])
        m.SmoothMeshLines('z', self.air_res, 1.4)

    def finalize_ports(self):
        self.port_objs = []
        for p in self.ports:
            yl = np.array(self.mesh.GetLines('y'))
            if p['stop'][1] > p['start'][1]:
                fsh = yl[10] - p['start'][1]
            else:
                fsh = p['start'][1] - yl[-11]
            p.setdefault('feedshift', float(fsh))
            plen = abs(p['stop'][1]-p['start'][1])
            po = self.FDTD.AddMSLPort(p['nr'], self.top, p['start'], p['stop'], 'y', 'z',
                                      excite=p['excite'], FeedShift=p.get('feedshift', 2.2),
                                      MeasPlaneShift=plen, priority=10)
            self.port_objs.append(po)
        return self.port_objs

    def cells(self):
        n = [len(self.mesh.GetLines(d)) for d in 'xyz']
        return n, int(np.prod(n))

    def mesh_stats(self):
        s = {}
        for d in 'xyz':
            l = np.array(self.mesh.GetLines(d)); dl = np.diff(l)
            s[d] = dict(n=len(l), min=float(dl.min()), max=float(dl.max()),
                        max_ratio=float(np.max(np.maximum(dl[1:]/dl[:-1], dl[:-1]/dl[1:]))))
        return s

    def run(self, sim_path, bc=None, verbose=0):
        if bc: self.FDTD.SetBoundaryCond(bc)
        if os.path.exists(sim_path):
            shutil.rmtree(sim_path)
        os.makedirs(sim_path)
        t = time.time()
        self.FDTD.Run(sim_path, verbose=verbose, cleanup=False)
        self.runtime = time.time()-t
        return self.runtime


def parse_run_log(sim_path):
    """Return number of timesteps and final energy from openEMS stdout not available;
    use et file instead (port excitation) -- fallback: read last line of any *.txt."""
    return None


def grade(lines, ratio=1.5, it=200):
    l = list(np.sort(lines))
    for _ in range(it):
        g = np.diff(l); changed = False
        new = list(l)
        ins = []
        for i in range(len(g)):
            nb = min(g[i-1] if i > 0 else g[i], g[i+1] if i < len(g)-1 else g[i])
            if g[i] > ratio*nb*1.0001:
                # split so that the piece next to the small neighbour is ~ratio*nb
                left_small = (i > 0 and g[i-1] == nb)
                step = min(ratio*nb, g[i]/2)
                ins.append(l[i] + step if left_small else l[i+1] - step)
        if not ins: break
        l = sorted(set(l + ins))
    return np.array(l)


def merge_lines(pts, tol):
    l = list(np.sort(np.array(pts, float)))
    while len(l) > 1:
        g = np.diff(l); i = int(np.argmin(g))
        if g[i] >= tol: break
        l[i:i+2] = [0.5*(l[i]+l[i+1])]
    return l


def band_edges(f, s11db, thr=-10.0):
    """contiguous band containing the minimum."""
    i = int(np.argmin(s11db))
    if s11db[i] > thr:
        return None, None
    a = i
    while a > 0 and s11db[a-1] <= thr: a -= 1
    b = i
    while b < len(f)-1 and s11db[b+1] <= thr: b += 1
    lo = f[a] if a > 0 else np.nan
    hi = f[b] if b < len(f)-1 else np.nan
    return lo, hi


def covers(f, s11db, lo, hi, thr=-10.0):
    m = (f >= lo) & (f <= hi)
    return bool(np.all(s11db[m] <= thr)), float(np.max(s11db[m]))


BANDS = {'B_F': (61.55e9, 62.61e9), 'B_F_ADC': (62.00e9, 62.59e9),
         'B_N': (60.25e9, 63.48e9), 'B_N_ADC': (61.62e9, 63.40e9),
         'B_REQ': (60e9, 64e9), 'B_F_TI': (60.75e9, 61.81e9), 'B_N_TI': (60.75e9, 63.98e9)}
