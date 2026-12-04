# EM_003 summary: reads results/em003_*.json + _S11.csv, prints band checks, gain, squint, SLL; overlay plot.
import glob, json, os, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__))
B = {'B_N': (60.25, 63.48), 'B_F': (61.55, 62.61), 'B_N_ADC': (61.62, 63.40), 'B_fb': (60.75, 63.32), 'B_REQ': (60, 64)}
def edges(f, s, t):
    i0 = np.argmin(s)
    if s[i0] > t: return None, None
    a = i0
    while a > 0 and s[a-1] <= t: a -= 1
    b = i0
    while b < len(s)-1 and s[b+1] <= t: b += 1
    return f[a], f[b]
fig, ax = plt.subplots(figsize=(8, 4.5))
for j in sorted(glob.glob(os.path.join(H, 'results', 'em003_*.json'))):
    r = json.load(open(j)); n = r['name']
    d = np.loadtxt(os.path.join(H, 'results', n + '_S11.csv'), delimiter=','); f, s = d[:, 0], d[:, 1]
    w = {k: float(np.max(s[(f >= lo-1e-6) & (f <= hi+1e-6)])) for k, (lo, hi) in B.items()}
    pts = [float(np.interp(x, f, s)) for x in (60.25, 61.55, 62.0, 62.61, 63.48)]
    print('\n##', n, '| cells', r['cells'], '| steps', r.get('timesteps_recorded'), '| t', r.get('runtime_s'))
    print(' S11 60.25/61.55/62.0/62.61/63.48: ' + ' / '.join('%.1f' % p for p in pts))
    print(' worst: ' + ', '.join('%s %.2f' % kv for kv in w.items()),
          '| Mode N(-4) %s | Mode F(-10) %s | fb(-4) %s' % ('PASS' if w['B_N'] <= -4 else 'FAIL', 'PASS' if w['B_F'] <= -10 else 'FAIL', 'PASS' if w['B_fb'] <= -4 else 'FAIL'))
    print(' fmin %.3f S11min %.1f' % (f[np.argmin(s)], s.min()), ' bands -10/-6/-4:', [edges(f, s, t) for t in (-10, -6, -4)])
    far = r.get('far')
    if far:
        for k, v in far.items():
            e = v['cuts']['E_el_yz']; hz = v['cuts']['H_az_xz']
            print('  %s GHz: G %.2f dBi, Gbs %.2f, eff %.2f, el pk %+d deg, el SLL %s, el HPBW %d, az HPBW %d' % (
                k, v['G_dBi'], e['broadside_G_dBi'], v['eff_rad'], e['peak_theta_deg'], 'n/a' if e['SLL_dB'] is None else '%.1f' % e['SLL_dB'], e['HPBW_deg'], hz['HPBW_deg']))
        gmax = max(v['G_dBi'] for k, v in far.items() if 60 <= float(k) <= 64)
        sq = [far[k]['cuts']['E_el_yz']['peak_theta_deg'] for k in far if 61.62 <= float(k) <= 63.40]
        print('  Gmax(60-64, sampled) %.2f dBi; squint 61.62-63.40: %+d..%+d deg' % (gmax, min(sq), max(sq)))
    ax.plot(f, s, label=n.replace('em003_', '')[:60], lw=1)
for k, c in (('B_N', 'b'), ('B_F', 'g')): ax.axvspan(*B[k], color=c, alpha=.1)
ax.axhline(-4, c='r', ls=':'); ax.axhline(-10, c='r', ls=':'); ax.set_xlim(58, 66); ax.set_ylim(-35, 0); ax.grid()
ax.legend(fontsize=5); ax.set_xlabel('GHz'); ax.set_ylabel('S11 dB'); fig.tight_layout(); fig.savefig(os.path.join(H, 'plots', 'em003_S11_overlay.png'), dpi=120)
