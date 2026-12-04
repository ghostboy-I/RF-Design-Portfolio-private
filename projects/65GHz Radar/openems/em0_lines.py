# EM-0: line characterisation (GCPW 50 ohm, microstrip 50/100/85-ish ohm). rev 0.3 pre-G3 exploratory
import sys, os, json, argparse
import numpy as np
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from emlib import *

ap = argparse.ArgumentParser()
ap.add_argument('--kind', default='gcpw')       # gcpw | msl
ap.add_argument('--W', type=float, default=0.218)
ap.add_argument('--gap', type=float, default=0.100)
ap.add_argument('--metal', default='pec')       # pec | cu | curough
ap.add_argument('--fine', type=float, default=0.02)
ap.add_argument('--tag', default='')
ap.add_argument('--tand', type=float, default=0.0037)
a = ap.parse_args()

Ltot, plen = 15.0, 2.5
sig = None
if a.metal == 'cu': sig = SIGMA_CU
if a.metal == 'curough': sig = sigma_rough()[0]
M = Model('line', metal='pec' if a.metal == 'pec' else 'sheet', sigma=sig, fine=a.fine,
          sub=dict(tand=a.tand), air_res=0.15)
h = M.sub['h']
M.board(-2.0, 2.0, -Ltot/2, Ltot/2)
y0, y1 = -Ltot/2, Ltot/2
W = a.W
if a.kind == 'gcpw':
    gw = 2.0 - W/2 - a.gap
    for s in (-1, 1):
        M.rect(s*(W/2+a.gap), s*2.0, y0, y1, res=a.fine)
        xv = s*(W/2+a.gap+0.1+0.05)
        for yv in np.arange(y0+0.15, y1, 0.3):
            M.via(xv, yv, 0.1)
M.rect(-W/2, W/2, y0, y1, res=a.fine, port=True)
M.top.AddBox([-W/2, y0+plen, h], [W/2, y1-plen, h], priority=10)
M.ports = [dict(nr=1, start=[-W/2, y0, h], stop=[W/2, y0+plen, 0], excite=1),
           dict(nr=2, start=[-W/2, y1, h], stop=[W/2, y1-plen, 0], excite=0)]
M.build_mesh((-3.5, 3.5, y0, y1, 0, 2.5))
P = M.finalize_ports()
n, nc = M.cells(); st = M.mesh_stats()
print('cells', n, nc, st, flush=True)
name = f"em0_{a.kind}_W{W:.3f}" + (f"_g{a.gap:.3f}" if a.kind == 'gcpw' else '') + f"_{a.metal}{a.tag}"
sp = os.path.join(HERE, 'sim_' + name)
rt = M.run(sp, bc=['PML_8', 'PML_8', 'PML_8', 'PML_8', 'PEC', 'PML_8'])
f = np.arange(58e9, 66e9+1, 25e6)
for p in P: p.CalcPort(sp, f)
Zref = P[0].Z_ref
for p in P: p.CalcPort(sp, f, ref_impedance=Zref)
s11 = P[0].uf_ref/P[0].uf_inc; s21 = P[1].uf_ref/P[0].uf_inc
beta = np.real(P[0].beta)
eeff = (beta*C0/(2*np.pi*f))**2
Lm = Ltot - 2*plen
loss_db_mm = -20*np.log10(np.abs(s21))/Lm
# S21 phase-based eeff cross-check
ph = np.unwrap(np.angle(s21)); beta2 = -ph/(Lm*1e-3)
eeff2 = (beta2*C0/(2*np.pi*f))**2
# reference to 50 ohm
for p in P: p.CalcPort(sp, f, ref_impedance=50)
s11_50 = P[0].uf_ref/P[0].uf_inc
m = (f >= 60e9) & (f <= 64e9)
res = dict(test='EM-0', name=name, kind=a.kind, W=W, gap=a.gap, metal=a.metal, sigma=sig, tand=a.tand,
           openems=OPENEMS_VERSION, cells=nc, grid=n, mesh=st, runtime_s=rt,
           Z0_60_64=[float(np.min(np.real(Zref[m]))), float(np.max(np.real(Zref[m])))],
           Z0_62p4=float(np.real(np.interp(62.4e9, f, np.real(Zref)))),
           eeff_62p4=float(np.interp(62.4e9, f, eeff)), 
           loss_dB_per_mm_60=float(np.interp(60e9, f, loss_db_mm)),
           loss_dB_per_mm_62p4=float(np.interp(62.4e9, f, loss_db_mm)),
           loss_dB_per_in_60=float(np.interp(60e9, f, loss_db_mm))*25.4,
           s11_matched_max_dB=float(np.max(20*np.log10(np.abs(s11[m])))),
           s11_50ohm_max_dB_10mm=float(np.max(20*np.log10(np.abs(s11_50[m])))),
           lambda_g_62p4_mm=float(C0/62.4e9/np.sqrt(np.interp(62.4e9, f, eeff))*1e3))
print(json.dumps(res, indent=1))
os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
json.dump(res, open(os.path.join(HERE, 'results', name + '.json'), 'w'), indent=1)
np.savetxt(os.path.join(HERE, 'results', name + '.csv'),
           np.c_[f/1e9, np.real(Zref), np.imag(Zref), eeff, loss_db_mm, 20*np.log10(np.abs(s11)), 20*np.log10(np.abs(s21))],
           delimiter=',', header='f_GHz,ReZ0,ImZ0,eeff,loss_dB_per_mm,S11_dB_refZ0,S21_dB_refZ0')
fig, ax = plt.subplots(1, 3, figsize=(13, 3.6))
ax[0].plot(f/1e9, np.real(Zref)); ax[0].set_ylabel('Re Z0 (ohm)')
ax[1].plot(f/1e9, eeff); ax[1].set_ylabel('eeff')
ax[2].plot(f/1e9, loss_db_mm); ax[2].axhline(0.084, ls='--', c='k'); ax[2].set_ylabel('loss dB/mm')
for x in ax: x.grid(); x.set_xlabel('GHz')
fig.suptitle(name + ' (openEMS %s, rev0.3 pre-G3)' % OPENEMS_VERSION); fig.tight_layout()
fig.savefig(os.path.join(HERE, 'plots', name + '.png'), dpi=110)
shutil.rmtree(sp, ignore_errors=True)
