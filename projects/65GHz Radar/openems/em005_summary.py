# EM_005 summary: criteria + Mode N/F chirp-start windows for em004 x2.0 and em005 runs (EM_OUT=simscratch/EM_005).
import os, sys, glob, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from em004_summary import summarize, DIRS, rdir
def windows(f, s, lo_off, hi_off, thr, st):
    ok = []
    for x in np.arange(st[0], st[1] + 1e-9, 0.01):
        m = (f >= x + lo_off - 1e-6) & (f <= x + hi_off + 1e-6)
        ok.append(bool(np.all(s[m] <= thr)))
    xs = np.arange(st[0], st[1] + 1e-9, 0.01); ok = np.array(ok)
    if not ok.any(): return 'none'
    segs, i = [], 0
    while i < len(ok):
        if ok[i]:
            j = i
            while j + 1 < len(ok) and ok[j + 1]: j += 1
            segs.append('%.2f-%.2f' % (xs[i], xs[j])); i = j + 1
        else: i += 1
    return ', '.join(segs)
pats = sys.argv[1:] or ['em004_N*m2.00*h0.1020*', 'em005_*']
out = []
for pat in pats:
    for j in sorted({os.path.basename(x): x for x in sum([glob.glob(os.path.join(d, 'results', pat + '.json')) for d in DIRS], [])}.values()):
        if 'summary' in j: continue
        r = json.load(open(j)); o = summarize(r)
        d = np.loadtxt(os.path.join(rdir(o['name']), 'results', o['name'] + '_S11.csv'), delimiter=','); f, s = d[:, 0], d[:, 1]
        o['winF'] = windows(f, s, 0.45, 1.04, -10, (60.0, 62.94)); o['winN'] = windows(f, s, 0.71, 2.49, -4, (60.75, 61.38))
        o['F_at'] = {st: float(s[(f >= st+0.45-1e-6) & (f <= st+1.04+1e-6)].max()) for st in (61.10, 61.13, 61.55)}
        out.append(o)
        print('\n##', o['name'], '| cells', o['cells'], '| runtime', round(o['runtime_s'] or 0))
        print(' fmin %.3f S11min %.1f | N_ADC %.2f F_ADC %.2f N_ramp %.2f F_ramp %.2f | F(start 61.10/61.13/61.55) %s' % (o['fmin'], o['s11min'], o['worst']['N_ADC'], o['worst']['F_ADC'], o['worst']['N_ramp'], o['worst']['F_ramp'], ['%.2f' % v for v in o['F_at'].values()]))
        print(' Mode F start window: %s | Mode N start window: %s' % (o['winF'], o['winN']))
        if 'rows' in o: print(' Gmax %.2f @%.2f G62 %.2f squint N_ADC %s F_ADC %s dGbs N %.2f F %.2f' % (o['Gmax'], o['f_Gmax'], o['G62'], o['sq_N_ADC'], o['sq_F_ADC'], o['dGbs_N_ADC'], o['dGbs_F_ADC']))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', 'em005_summary.json'), 'w'), indent=1, default=float)
