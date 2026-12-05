# EM_004 summary (rev 0.4 CD_005): reads results/em004_*.json + _S11.csv, checks EM_004 criteria; overlay plots.
import glob, json, os, sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__))
DIRS = [H] + ([os.environ['EM_OUT']] if os.environ.get('EM_OUT') else [])
def rdir(n): return [d for d in DIRS if os.path.exists(os.path.join(d, 'results', n + '_S11.csv'))][-1]
B = {'N_ramp': (60.75, 63.32), 'N_ADC': (61.46, 63.24), 'F_ramp': (61.55, 62.61), 'F_ADC': (62.00, 62.59),
     'N_old': (60.25, 63.48), 'REQ': (60.0, 64.0)}
def edges(f, s, t):
    i0 = np.argmin(s)
    if s[i0] > t: return None, None
    a = i0
    while a > 0 and s[a-1] <= t: a -= 1
    b = i0
    while b < len(s)-1 and s[b+1] <= t: b += 1
    return round(float(f[a]), 3), round(float(f[b]), 3)
def inb(k, x, band): lo, hi = B[band]; return lo - 1e-6 <= float(x) <= hi + 1e-6
def summarize(r):
    n = r['name']; d = np.loadtxt(os.path.join(rdir(n), 'results', n + '_S11.csv'), delimiter=','); f, s = d[:, 0], d[:, 1]
    w = {k: float(np.max(s[(f >= lo-1e-6) & (f <= hi+1e-6)])) for k, (lo, hi) in B.items()}
    o = dict(name=n, cells=r['cells'], mesh=r['mesh'], steps=r.get('timesteps_recorded'), t_end_ns=r.get('t_end_ns'),
             runtime_s=r.get('runtime_s'), end_dB=r['end_criteria_dB'], openems=r['openems'], worst=w,
             fmin=float(f[np.argmin(s)]), s11min=float(s.min()), bw={t: edges(f, s, t) for t in (-10, -6, -4)},
             reqN=w['N_ADC'] <= -4, reqF=w['F_ADC'] <= -10, tgtNramp=w['N_ramp'] <= -4, tgtFramp=w['F_ramp'] <= -10)
    far = r.get('far')
    if far:
        rows = []
        for k, v in sorted(far.items(), key=lambda kv: float(kv[0])):
            e = v['cuts']['E_el_yz']
            rows.append(dict(f=float(k), G=v['G_dBi'], Gbs=e['broadside_G_dBi'], eff=v['eff_rad'], el=e['peak_theta_deg'],
                             SLL=e['SLL_dB'], hpbw_el=e['HPBW_deg'], hpbw_az=v['cuts']['H_az_xz']['HPBW_deg']))
        o['rows'] = rows
        o['Gmax'] = max(x['G'] for x in rows if 60 <= x['f'] <= 64)
        o['f_Gmax'] = [x['f'] for x in rows if x['G'] == o['Gmax']][0]
        for bd in ('N_ADC', 'F_ADC'):
            sq = [x['el'] for x in rows if inb(0, x['f'], bd)]
            o['sq_' + bd] = (min(sq), max(sq))
            o['dGbs_' + bd] = max(x['G'] - x['Gbs'] for x in rows if inb(0, x['f'], bd))
        o['G62'] = [x['G'] for x in rows if abs(x['f'] - 62.0) < 1e-6][0]
    return o
if __name__ == '__main__':
    pat = sys.argv[1] if len(sys.argv) > 1 else 'em004_*'
    out = []
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for j in sorted({os.path.basename(x): x for x in sum([glob.glob(os.path.join(d, 'results', pat + '.json')) for d in DIRS], [])}.values(), key=os.path.basename):
        if 'summary' in j: continue
        r = json.load(open(j)); o = summarize(r); out.append(o)
        print('\n##', o['name'], '| cells', o['cells'], '| steps', o['steps'], '| t_end ns', o['t_end_ns'], '| runtime s', o['runtime_s'])
        print(' mesh min/max mm:', {k: (round(v['min'], 4), round(v['max'], 4)) for k, v in o['mesh'].items()})
        print(' worst S11:', ', '.join('%s %.2f' % kv for kv in o['worst'].items()))
        print(' fmin %.3f S11min %.1f bands -10/-6/-4: %s' % (o['fmin'], o['s11min'], o['bw']))
        print(' REQ-001a N_ADC(-4) %s, F_ADC(-10) %s | targets N_ramp(-4) %s, F_ramp(-10) %s' % tuple('PASS' if o[k] else 'FAIL' for k in ('reqN', 'reqF', 'tgtNramp', 'tgtFramp')))
        if 'rows' in o:
            for x in o['rows']:
                print('  %.2f GHz: G %.2f Gbs %.2f dG %.2f eff %.2f el %+d SLL %s HPBWel %d az %d' % (x['f'], x['G'], x['Gbs'], x['G']-x['Gbs'], x['eff'], x['el'],
                      'n/a' if x['SLL'] is None else '%.1f' % x['SLL'], x['hpbw_el'], x['hpbw_az']))
            print('  Gmax(60-64) %.2f dBi @ %.2f; G(62.0) %.2f; squint N_ADC %+d..%+d, F_ADC %+d..%+d; max(G-Gbs) N_ADC %.2f dB, F_ADC %.2f dB' % (
                o['Gmax'], o['f_Gmax'], o['G62'], *o['sq_N_ADC'], *o['sq_F_ADC'], o['dGbs_N_ADC'], o['dGbs_F_ADC']))
        d = np.loadtxt(os.path.join(rdir(o['name']), 'results', o['name'] + '_S11.csv'), delimiter=',')
        ax.plot(d[:, 0], d[:, 1], label=o['name'].replace('em004_', '')[:70], lw=1)
    for k, c in (('N_ADC', 'b'), ('F_ADC', 'g')): ax.axvspan(*B[k], color=c, alpha=.1, label=k)
    ax.axhline(-4, c='r', ls=':'); ax.axhline(-10, c='r', ls=':'); ax.set_xlim(58, 66); ax.set_ylim(-35, 0); ax.grid()
    ax.legend(fontsize=5); ax.set_xlabel('GHz'); ax.set_ylabel('S11 dB'); fig.tight_layout()
    fig.savefig(os.path.join(H, 'plots', 'em004_S11_overlay%s.png' % ('' if pat == 'em004_*' else '_' + pat.replace('*', '').strip('_'))), dpi=120)
    json.dump(out, open(os.path.join(H, 'results', 'em004_summary.json'), 'w'), indent=1, default=float)
