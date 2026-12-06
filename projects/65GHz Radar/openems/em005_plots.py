# EM_005 plots + per-corner common RX/TX Mode F start windows and best start (max-min margin).
import os, glob, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, 'results')
def ld(p): g = glob.glob(os.path.join(R, p + '_S11.csv')); assert len(g) == 1, p; d = np.loadtxt(g[0], delimiter=','); return d[:, 0], d[:, 1]
def wF(f, s, st): return s[(f >= st+0.45-1e-6) & (f <= st+1.04+1e-6)].max()
RXo = 'em004_N6*q0.254x0.720*m2.00*h0.1020*'; RXq = 'em005_N6*q0.380x0.800*h%s*'; RXp = 'em005_N6*L1257*'
RXa = 'em005_N6*q0.400x0.860*'; TX = lambda h: ('em004_N4*ls1.357*m2.00*h0.1020*' if h == '0.1020' else 'em005_N4*h%s*' % h)
st = np.round(np.arange(60.0, 62.95, 0.01), 2)
fig, ax = plt.subplots(figsize=(8, 4.5))
for lab, p in (('RX CD_005 QWT 0.254x0.720', RXo), ('RX QWT 0.400x0.860', RXa), ('RX QWT 0.380x0.800 (rec.)', RXq % '0.1020'), ('RX patches -12 um', RXp), ('TX CD_005', TX('0.1020'))):
    f, s = ld(p); ax.plot(f, s, label=lab)
ax.axvspan(62.0, 62.59, color='g', alpha=.12, label='F_ADC @61.55'); ax.axvspan(61.46, 63.24, color='b', alpha=.06, label='N_ADC')
ax.axhline(-10, c='r', ls=':'); ax.axhline(-4, c='r', ls=':'); ax.set_xlim(60, 64); ax.set_ylim(-35, 0); ax.grid(); ax.legend(fontsize=7)
ax.set_xlabel('GHz'); ax.set_ylabel('S11 dB'); ax.set_title('EM_005 options, h 0.102, openEMS x2.0, -50 dB'); fig.tight_layout(); fig.savefig(os.path.join(H, 'plots', 'em005_options_S11.png'), dpi=120)
fig, axs = plt.subplots(1, 2, figsize=(12, 4.5)); fig2, ax2 = plt.subplots(figsize=(8, 3.5))
for i, h in enumerate(('0.0847', '0.0893', '0.1020', '0.1147', '0.1193')):
    fr, sr = ld(RXq % h); ft, stx = ld(TX(h))
    axs[0].plot(fr, sr, label='h ' + h); axs[1].plot(ft, stx, label='h ' + h)
    m = np.array([max(wF(fr, sr, x), wF(ft, stx, x)) for x in st]); ok = st[m <= -10]
    b = int(np.argmin(m)); print('h %s: RX+TX common Mode F start window %s ; best start %.2f (worst %.2f dB); at 61.55: RX %.2f TX %.2f' % (
        h, ('%.2f-%.2f' % (ok.min(), ok.max())) if len(ok) else 'none', st[b], m[b], wF(fr, sr, 61.55), wF(ft, stx, 61.55)))
    if len(ok): ax2.plot([ok.min(), ok.max()], [i, i], lw=6)
    ax2.plot(st[b], i, 'kx')
ax2.set_yticks(range(5)); ax2.set_yticklabels(['h 0.0847', 'h 0.0893', 'h 0.1020', 'h 0.1147', 'h 0.1193']); ax2.axvline(61.55, c='r', ls=':')
ax2.set_xlabel('Mode F chirp start (GHz)'); ax2.set_title('RX(QWT 0.38x0.80)+TX common Mode F start windows, x2.0'); ax2.grid(); fig2.tight_layout(); fig2.savefig(os.path.join(H, 'plots', 'em005_e_start_windows.png'), dpi=120)
for a, t in zip(axs, ('RX6 QWT 0.380x0.800', 'TX4 CD_005 ls 1.357')):
    a.axhline(-10, c='r', ls=':'); a.set_xlim(60, 64); a.set_ylim(-30, 0); a.grid(); a.legend(fontsize=7); a.set_title(t + ', x2.0'); a.set_xlabel('GHz')
fig.tight_layout(); fig.savefig(os.path.join(H, 'plots', 'em005_e_h_corners_S11.png'), dpi=120)
f, s = ld(RXq % '0.1020'); ft, stx = ld(TX('0.1020')); m = np.array([max(wF(f, s, x), wF(ft, stx, x)) for x in st]); print('nominal rec. best start', st[np.argmin(m)], m.min())
f, s = ld(RXo); m = np.array([max(wF(f, s, x), wF(ft, stx, x)) for x in st]); print('nominal CD_005 best start', st[np.argmin(m)], m.min())
