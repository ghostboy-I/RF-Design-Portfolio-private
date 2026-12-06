# EM_005 (rev 0.4): copy of em004_feed.py with name prefix em005 (RX Mode F match options, x2.0).
# EM_004 (rev 0.4 candidate, CD_005): copy of em003_feed.py; pattern grid 60-64 GHz @0.2 GHz + EM_004 points; name prefix em004.
# Derived from em002_stagger.py: section 1 (--wq x --lq) at the GCPW/MSL side, section 2 (--wq2 x --lq2) at patch 1.
# Mesh scale: --scale k divides fine/edge/board_res/air by k and multiplies substrate cells by k (EM-2c).
# --Ls gives per-patch lengths (comma list, feed end first); otherwise all patches = --L. rev 0.3 pre-G3 exploratory
# Feed: 50 ohm GCPW (port from -y PML edge) -> microstrip QWT -> patch 1 -> series lines -> patch N.
# mode 'edge': 50 ohm microstrip straight into patch 1 edge, Zin de-embedded to the edge (resonance, R_edge).
import sys, os, json, argparse, shutil
import numpy as np
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from emlib import *
OUT = os.environ.get('EM_OUT', HERE)  # EM_004: output root (sim_*, results/, plots/); tmpfs used when /home was full

ap = argparse.ArgumentParser()
ap.add_argument('--N', type=int, default=1)
ap.add_argument('--L', type=float, default=1.252)
ap.add_argument('--W', type=float, default=1.605)
ap.add_argument('--ws', type=float, default=0.059)    # series line width
ap.add_argument('--ls', type=float, default=1.515)    # series line length
ap.add_argument('--wq', type=float, default=0.254)    # QWT width (0 = none)
ap.add_argument('--lq', type=float, default=0.72)
ap.add_argument('--wq2', type=float, default=0.0)
ap.add_argument('--lq2', type=float, default=0.0)
ap.add_argument('--scale', type=float, default=1.0)
ap.add_argument('--mode', default='qwt')              # qwt | edge
ap.add_argument('--feed', default='gcpw')             # gcpw | msl
ap.add_argument('--lfeed', type=float, default=3.0)   # GCPW length after port
ap.add_argument('--metal', default='pec')
ap.add_argument('--h', type=float, default=0.102)
ap.add_argument('--er', type=float, default=3.48)
ap.add_argument('--fine', type=float, default=0.02)
ap.add_argument('--edge', type=float, default=0.05)
ap.add_argument('--board_res', type=float, default=0.083)
ap.add_argument('--air', type=float, default=0.2)
ap.add_argument('--board', default='col')             # col | 10x10
ap.add_argument('--nf2ff', type=int, default=1)
ap.add_argument('--end', type=float, default=-40)
ap.add_argument('--nz', type=int, default=4)
ap.add_argument('--tag', default='')
ap.add_argument('--keep', type=int, default=1)
ap.add_argument('--post', type=int, default=0)
ap.add_argument('--Ls', default='')
ap.add_argument('--port', default='msl')  # msl (feed into -y PML) | lumped (closed box, 50 ohm lumped port at board edge)
a = ap.parse_args()
if a.scale != 1.0:
    a.fine/=a.scale; a.edge/=a.scale; a.board_res/=a.scale; a.air/=a.scale; a.nz=int(round(a.nz*a.scale))

sig = None
if a.metal == 'cu': sig = SIGMA_CU
if a.metal == 'curough': sig = sigma_rough()[0]
M = Model('ant', metal='pec' if a.metal == 'pec' else 'sheet', sigma=sig, fine=a.fine, edge=a.edge,
          board_res=a.board_res, air_res=a.air, end_db=a.end, nz_sub=a.nz, sub=dict(h=a.h, er=a.er))
h = a.h
plen = 2.5
Wg, gap = 0.218, 0.100
Wm50 = 0.232
# --- y layout ---
ys = 0.0                                  # domain/board -y edge (in PML)
if a.mode == 'edge':
    yq0 = ys + plen + a.lfeed              # microstrip 50 ohm, patch edge at yq0
    yp = yq0
else:
    yg = ys + plen + a.lfeed               # end of GCPW
    yq0 = yg + 0.15                        # 0.15 mm 50 ohm microstrip after GCPW grounds stop
    yq1 = yq0 + (a.lq if a.wq > 0 else 0)
    yp = yq1 + (a.lq2 if a.wq2 > 0 else 0)
Ls = [float(v) for v in a.Ls.split(',')] if a.Ls else [a.L]*a.N
assert len(Ls) == a.N
patches = []
y = yp
for k in range(a.N):
    patches.append((y, y + Ls[k])); y += Ls[k]
    if k < a.N-1: y += a.ls
ytop = y
# board
if a.board == '10x10':
    yc = 0.5*(patches[0][0]+patches[-1][1]); bx = (-5.0, 5.0); by = (ys, max(yc+5.0, ytop+2.0))
else:
    bx = (-(a.W/2+2.5), a.W/2+2.5); by = (ys, ytop+2.5)
M.board(bx[0], bx[1], by[0], by[1])
# feed
if a.mode == 'edge' or a.feed == 'msl':
    yend = yq0 if a.mode == 'edge' else yq0
    M.strip_feed(ys, yend, Wm50, port_len=plen)
    Wport = Wm50
else:
    M.gcpw_feed(ys, yg, W=Wg, gap=gap, gw=0.8, port_len=(plen if a.port == 'msl' else None))
    M.rect(-Wm50/2, Wm50/2, yg, yq0, res=a.fine)  # short 50 ohm msl section
    Wport = Wg
if a.mode != 'edge' and a.wq > 0:
    M.rect(-a.wq/2, a.wq/2, yq0, yq1, res=a.fine)
if a.mode != 'edge' and a.wq2 > 0:
    M.rect(-a.wq2/2, a.wq2/2, yq1, yp, res=a.fine)
for k, (p0, p1) in enumerate(patches):
    M.rect(-a.W/2, a.W/2, p0, p1, res=a.edge)
    if k < a.N-1:
        M.rect(-a.ws/2, a.ws/2, p1, patches[k+1][0], res=a.fine)
air_side, air_top, air_bot = 3.0, 3.0, 2.0
pml_air = 8*a.air
dom = (bx[0]-air_side-pml_air, bx[1]+air_side+pml_air, ys if a.port == 'msl' else ys-air_side-pml_air, by[1]+air_side+pml_air,
       -air_bot-pml_air, h+air_top+pml_air)
M.build_mesh(dom)
if a.port == 'msl':
    P = M.finalize_ports()
else:
    yl_ = np.array(M.mesh.GetLines('y')); ypt = float(yl_[np.argmin(np.abs(yl_ - (ys + 0.03)))])
    xl_ = np.array(M.mesh.GetLines('x')); xin = xl_[(xl_ > -Wg/2) & (xl_ < Wg/2)]
    P = [M.FDTD.AddLumpedPort(1, 50, [float(xin.min()), ypt, 0], [float(xin.max()), ypt, h], 'z', excite=1, priority=5)]
    print('lumped port at y =', ypt, 'x', xin.min(), xin.max())
fpat = np.unique(np.round(np.r_[np.arange(60.0, 64.001, 0.2), 60.75, 61.46, 62.4, 63.24, 63.32, 63.5, 62.59]*1e9))
nf = None
if a.nf2ff:
    L = [np.array(M.mesh.GetLines(d)) for d in 'xyz']
    st = [L[0][11], L[1][11], L[2][11]]; sp_ = [L[0][-12], L[1][-12], L[2][-12]]
    nf = M.FDTD.CreateNF2FFBox(start=st, stop=sp_, directions=[True, True, a.port != 'msl', True, True, True], frequency=fpat)  # EM_004: FD recording at fpat (disk)  # msl: -y face skipped (feed crosses it)
n, nc = M.cells(); mst = M.mesh_stats()
name = (f"em005_N{a.N}_{a.mode}_L{('-'.join('%d' % round(v*1000) for v in Ls)) if a.Ls else '%.3f' % a.L}_W{a.W:.3f}_ws{a.ws:.3f}_ls{a.ls:.3f}"
        f"_q{a.wq:.3f}x{a.lq:.3f}-{a.wq2:.3f}x{a.lq2:.3f}{'_m%.2f' % a.scale if a.scale != 1 else ''}_{a.feed}{'_lp' if a.port == 'lumped' else ''}_{a.metal}_h{a.h:.4f}_er{a.er:.2f}{a.tag}")
print(name, "cells", n, nc, json.dumps(mst), flush=True); print("XL", np.round(M.mesh.GetLines("x"),4).tolist()) if os.environ.get("XL") else None
sp = os.path.join(OUT, 'sim_' + name)
def _prev_rt():
    try: return json.load(open(os.path.join(OUT, 'results', name + '.json')))['runtime_s']
    except Exception: return None
rt = M.run(sp) if not a.post else _prev_rt()
f = np.arange(58e9, 66e9+1, 25e6)
P[0].CalcPort(sp, f, ref_impedance=50)
s11 = P[0].uf_ref/P[0].uf_inc; s11db = 20*np.log10(np.abs(s11))
Zin = P[0].uf_tot/P[0].if_tot
res = dict(test='EM-1' if a.N == 1 else 'EM-2', name=name, args=vars(a), openems=OPENEMS_VERSION,
           cells=nc, grid=n, mesh=mst, runtime_s=rt, end_criteria_dB=a.end,
           boundaries='PML_8 all six sides; board/feed run into -y PML (semi-infinite feed side)',
           patches_y=patches, board=[bx, by], domain=dom)
# timesteps / end criterion
try:
    import h5py
    with open(os.path.join(sp, 'port_ut_1A'), 'r') as fh:
        lines = [l for l in fh if not l.startswith('%')]
    res['timesteps_recorded'] = len(lines)
    res['t_end_ns'] = float(lines[-1].split()[0])*1e9
except Exception as e:
    res['ts_err'] = str(e)
if a.mode == 'edge':
    # de-embed from port meas plane (y = plen) to patch edge (yq0) along 50 ohm msl
    P[0].Z_ref = None
    P[0].CalcPort(sp, f, ref_plane_shift=yq0)   # drawing units from port start; line Z_ref from fields
    Ze = P[0].uf_tot/P[0].if_tot
    i = int(np.argmax(np.real(Ze)))
    res['f_res_maxReZ_GHz'] = float(f[i]/1e9); res['R_edge_max'] = float(np.real(Ze[i]))
    # zero crossing of ImZ nearest to max
    res['Ze_62p4'] = [float(np.real(np.interp(62.4e9, f, np.real(Ze)))), float(np.interp(62.4e9, f, np.imag(Ze)))]
    np.savetxt(os.path.join(OUT, 'results', name + '_Zedge.csv'), np.c_[f/1e9, np.real(Ze), np.imag(Ze)],
               delimiter=',', header='f_GHz,ReZedge,ImZedge')
    P[0].CalcPort(sp, f, ref_impedance=50)
lo, hi = band_edges(f, s11db)
res['f_min_S11_GHz'] = float(f[np.argmin(s11db)]/1e9); res['S11_min_dB'] = float(np.min(s11db))
res['BW10_lo_GHz'] = None if lo is None else float(lo/1e9); res['BW10_hi_GHz'] = None if hi is None else float(hi/1e9)
for t_ in (-6.0, -4.0):
    l_, h_ = band_edges(f, s11db, t_); res['BW%d_lo_GHz' % -t_] = None if l_ is None else float(l_/1e9); res['BW%d_hi_GHz' % -t_] = None if h_ is None else float(h_/1e9)
res['Ls'] = Ls
res['bands'] = {k: dict(zip(['pass', 'worst_dB'], covers(f, s11db, *v))) for k, v in BANDS.items()}
np.savetxt(os.path.join(OUT, 'results', name + '_S11.csv'), np.c_[f/1e9, s11db, np.real(Zin), np.imag(Zin)],
           delimiter=',', header='f_GHz,S11_dB_50ohm,ReZin_portplane,ImZin_portplane')
# touchstone s1p
with open(os.path.join(OUT, 'results', name + '.s1p'), 'w') as fh:
    fh.write('! openEMS %s, %s, rev0.4 candidate EM_005, ref plane = GCPW/MSL port meas plane\n# GHZ S RI R 50\n' % (OPENEMS_VERSION, name))
    for fi, s in zip(f, s11): fh.write('%.4f %.6e %.6e\n' % (fi/1e9, s.real, s.imag))
fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(f/1e9, s11db, 'k'); ax.axhline(-10, c='r', ls=':')
for k, c in (('B_N', 'tab:blue'), ('B_F', 'tab:green')):
    ax.axvspan(BANDS[k][0]/1e9, BANDS[k][1]/1e9, color=c, alpha=0.15, label=k)
ax.set_xlabel('GHz'); ax.set_ylabel('S11 (dB, 50 ohm)'); ax.grid(); ax.legend()
ax.set_title(name, fontsize=7); fig.tight_layout(); fig.savefig(os.path.join(OUT, 'plots', name + '_S11.png'), dpi=110)

if nf is not None and a.mode != 'edge':
    P[0].CalcPort(sp, f, ref_impedance=50)
    th = np.arange(-180, 181, 1.0)
    out = {}
    phc = [0., 90.]
    # xz (phi 0) = H-plane/azimuth; yz (phi 90) = E-plane/elevation
    r = nf.CalcNF2FF(sp, fpat, th, phc, center=[0, 0, 0])
    fig, axs = plt.subplots(1, 2, figsize=(11, 4))
    for i, fp in enumerate(fpat):
        Pacc = float(np.interp(fp, f, P[0].P_acc)); Pinc = float(np.interp(fp, f, P[0].P_inc))
        D = float(r.Dmax[i]); Prad = float(r.Prad[i])
        eff = Prad/Pacc
        En = r.E_norm[i]
        Dpat = 20*np.log10(En/np.max(En)) + 10*np.log10(D)
        G = 10*np.log10(D*eff); Gr = 10*np.log10(D*Prad/Pinc)
        cuts = {}
        for j, nm in enumerate(['H_az_xz', 'E_el_yz']):
            c = Dpat[:, j]; ib = int(np.argmax(np.where(np.abs(th) <= 90, c, -1e9)))
            pk = c[ib]
            # HPBW around the peak
            a_ = ib
            while a_ > 0 and c[a_] > pk-3: a_ -= 1
            b_ = ib
            while b_ < len(th)-1 and c[b_] > pk-3: b_ += 1
            # first nulls -> SLL (within |theta|<=90)
            lo_ = ib
            while lo_ > 0 and c[lo_-1] < c[lo_]: lo_ -= 1
            hi_ = ib
            while hi_ < len(th)-1 and c[hi_+1] < c[hi_]: hi_ += 1
            side = np.r_[c[(np.abs(th) <= 90) & (np.arange(len(th)) < lo_)], c[(np.abs(th) <= 90) & (np.arange(len(th)) > hi_)]]
            sll = float(np.max(side)-pk) if len(side) else None
            cuts[nm] = dict(peak_theta_deg=float(th[ib]), peak_dBi=float(pk), HPBW_deg=float(th[b_]-th[a_]), SLL_dB=sll,
                            broadside_dBi=float(c[th == 0][0]), broadside_G_dBi=float(c[th == 0][0] + 10*np.log10(eff)))
            if fp in (60.8e9, 62.0e9, 63.2e9):
                axs[j].plot(th, c, label='%.2f GHz' % (fp/1e9))
        out['%.2f' % (fp/1e9)] = dict(Dmax_dBi=10*np.log10(D), eff_rad=eff, G_dBi=G, G_realized_dBi=Gr, Prad=Prad, Pacc=Pacc, cuts=cuts)
        np.savetxt(os.path.join(OUT, 'results', name + '_pat_%.2fGHz.csv' % (fp/1e9)), np.c_[th, Dpat],
                   delimiter=',', header='theta_deg,D_phi0_xz_H_az_dBi,D_phi90_yz_E_el_dBi')
    for j, t in enumerate(['H-plane xz (azimuth)', 'E-plane yz (elevation)']):
        axs[j].set_xlim(-90, 90); axs[j].set_ylim(-25, 16); axs[j].grid(); axs[j].legend(); axs[j].set_title(t)
        axs[j].set_xlabel('theta deg'); axs[j].set_ylabel('directivity dBi')
    fig.suptitle(name, fontsize=7); fig.tight_layout(); fig.savefig(os.path.join(OUT, 'plots', name + '_pat.png'), dpi=110)
    res['far'] = out
print(json.dumps({k: v for k, v in res.items() if k not in ('mesh',)}, indent=1, default=float))
json.dump(res, open(os.path.join(OUT, 'results', name + '.json'), 'w'), indent=1, default=float)
if not a.keep: shutil.rmtree(sp, ignore_errors=True)
