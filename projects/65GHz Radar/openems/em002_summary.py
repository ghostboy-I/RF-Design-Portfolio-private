# EM_002 summary table + S11 overlay plot from results/em002_*.json
import json, glob, os, sys, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__))
fs = sorted(glob.glob(os.path.join(H, 'results', 'em002_*.json')))
fig, ax = plt.subplots(figsize=(8, 4.5))
for fn in fs:
    r = json.load(open(fn)); nm = r['name']
    print('\n##', nm, 'Ls', r['Ls'], 'cells', r['cells'], 'rt', round(r['runtime_s'] or 0), 'ts', r.get('timesteps_recorded'))
    for t in (10, 6, 4):
        lo, hi = r['BW%d_lo_GHz' % t], r['BW%d_hi_GHz' % t]
        print(' -%d dB: %s-%s  BW %s' % (t, lo, hi, None if lo is None or hi is None or np.isnan(lo) or np.isnan(hi) else round(hi-lo, 3)))
    print(' S11min %.1f @ %.3f' % (r['S11_min_dB'], r['f_min_S11_GHz']), {k: round(v['worst_dB'], 1) for k, v in r['bands'].items()})
    for f, d in r.get('far', {}).items():
        e = d['cuts']['E_el_yz']; az = d['cuts']['H_az_xz']
        print(' %s D %.1f eff %.2f G %.1f Gbs %.1f Greal %.1f el_pk %+.0f el_HPBW %.0f SLL %s az_HPBW %.0f' % (f, d['Dmax_dBi'], d['eff_rad'], d['G_dBi'], e['broadside_G_dBi'], d['G_realized_dBi'], e['peak_theta_deg'], e['HPBW_deg'], None if e['SLL_dB'] is None else round(e['SLL_dB'], 1), az['HPBW_deg']))
    d = np.loadtxt(os.path.join(H, 'results', nm + '_S11.csv'), delimiter=',')
    ax.plot(d[:, 0], d[:, 1], label=nm.split('_W')[0])
for t in (-10, -6, -4): ax.axhline(t, c='r', ls=':')
ax.axvspan(61.55, 62.61, color='g', alpha=.12); ax.axvspan(60.25, 63.48, color='b', alpha=.06)
ax.set_xlim(58, 66); ax.set_xlabel('GHz'); ax.set_ylabel('S11 dB'); ax.grid(); ax.legend(fontsize=7)
fig.tight_layout(); fig.savefig(os.path.join(H, 'plots', 'em002_S11_overlay.png'), dpi=110)
