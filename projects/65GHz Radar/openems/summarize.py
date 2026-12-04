# Summarise EM-1/EM-2 JSON results as Markdown rows (rev 0.3 pre-G3 exploratory)
import json, glob, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
pat = sys.argv[1] if len(sys.argv) > 1 else 'em[12]_*.json'
for fn in sorted(glob.glob(os.path.join(HERE, 'results', pat))):
    d = json.load(open(fn))
    if 'far' not in d:
        continue
    b = d['bands']
    print('##', d['name'])
    print('cells %d grid %s runtime %.0f s, end %s dB, steps %s' % (d['cells'], d['grid'], d['runtime_s'] or 0, d['end_criteria_dB'], d.get('timesteps_recorded')))
    print('S11 min %.1f dB @ %.3f GHz; -10 dB band %s-%s GHz' % (d['S11_min_dB'], d['f_min_S11_GHz'], d['BW10_lo_GHz'], d['BW10_hi_GHz']))
    print(' '.join('%s:%s(%.1f)' % (k, 'P' if v['pass'] else 'F', v['worst_dB']) for k, v in b.items()))
    print('| f GHz | D dBi | eff | G dBi | Gr dBi | az HPBW | el HPBW | el peak deg | el SLL | az peak deg |')
    for f, v in d['far'].items():
        c = v['cuts']
        print('| %s | %.2f | %.3f | %.2f | %.2f | %.1f | %.1f | %.0f | %s | %.0f |' % (
            f, v['Dmax_dBi'], v['eff_rad'], v['G_dBi'], v['G_realized_dBi'], c['H_az_xz']['HPBW_deg'],
            c['E_el_yz']['HPBW_deg'], c['E_el_yz']['peak_theta_deg'],
            'n/a' if c['E_el_yz']['SLL_dB'] is None else '%.1f' % c['E_el_yz']['SLL_dB'], c['H_az_xz']['peak_theta_deg']))
