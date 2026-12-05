# EM_004-e: chirp start-frequency windows that pass REQ-001a at each h corner (S11 only), plus full-ramp windows.
# Mode N: ramp 2.57 GHz, ADC = start + 0.71 .. start + 2.49 (60.75 -> 61.46..63.24); allowed start 60.75..61.38 GHz
# Mode F: ramp 1.06 GHz, ADC = start + 0.45 .. start + 1.04 (61.55 -> 62.00..62.59); allowed start 60.00..62.94 GHz
import glob, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from em004_summary import DIRS, rdir
MODES = {'N': dict(start=(60.75, 61.38), adc=(0.71, 2.49), ramp=2.57, thr=-4.0),
         'F': dict(start=(60.00, 62.94), adc=(0.45, 1.04), ramp=1.06, thr=-10.0)}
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
pat = sys.argv[1] if len(sys.argv) > 1 else 'em004_*'
for j in sorted({os.path.basename(x): x for x in sum([glob.glob(os.path.join(d, 'results', pat + '.json')) for d in DIRS], [])}.values(), key=os.path.basename):
    n = os.path.basename(j)[:-5]
    if 'summary' in n: continue
    d = np.loadtxt(os.path.join(rdir(n), 'results', n + '_S11.csv'), delimiter=','); f, s = d[:, 0], d[:, 1]
    out = []
    for k, m in MODES.items():
        adc = windows(f, s, m['adc'][0], m['adc'][1], m['thr'], m['start'])
        full = windows(f, s, 0.0, m['ramp'], m['thr'], m['start'])
        out.append('%s(%.0f dB) start ADC-pass: %s | full-ramp-pass: %s' % (k, m['thr'], adc, full))
    print(n); print('   fmin %.3f GHz, S11min %.1f dB; ' % (f[np.argmin(s)], s.min()) + ' ; '.join(out))
