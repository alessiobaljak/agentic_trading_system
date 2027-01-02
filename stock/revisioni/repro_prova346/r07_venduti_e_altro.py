"""I venduti difficili da prendere in prestito; la chiusura non annunciata del 5/12/2018; interessi dal regolamento; quanto e' solido il 2022; il 2021-2024 da solo."""
from base import *
cal, P, H, P3, C = pezzi(); i0 = C.i0; idx = cal[i0:]; c = pd.Series(C.c, index=cal)[idx]; spy = P['SPY'].AC.pct_change()[idx]; f = pd.read_parquet(USC / 'posizioni_notte.parquet'); nt = notte(f); NG = somma(P3, TERZI); DAT = RADICE / 'ricerca/dati'
def r(n, x): m = misura(x, c, spy); print(f"{n:72s} {m['annuo']:6.2f} {m['discesa']:7.2f} t {m['t']:.2f} anni", list(anni(x).values()), 'oltre 21-24', [v[0] for k, v in oltre(x, c).items() if k > 2020])
A, D = C.gira346(*NG, nt=nt, tetto=.9); r('A', A); r('A +0,01%', C.gira346(*NG, nt=notte(f, 1e-4), tetto=.9)[0])
# venduti
a = pd.read_csv(DAT / 'alpaca_titoli_2026-12-24.csv', keep_default_na=False, dtype=str); noti, facili = set(a.symbol), set(a.symbol[a.easy_to_borrow == 'True']); Z = tavola(); o = pd.concat([pd.read_parquet(DAT / x, columns=['g', 'sim', 'osc_g']) for x in ('p176_sviluppo.parquet', 'p176_500_sviluppo.parquet')]).drop_duplicates(['g', 'sim']); Z = Z.merge(o, on=['g', 'sim'], how='left'); Z['osc_p'] = Z.groupby('g').osc_g.rank(pct=True)
f = scegli(Z); f['usd'] = f.val * (f.lato * f.y.fillna(0) - SEC - np.where(f.lato < 0, PREST / 360 * f.giorni.fillna(1), 0)) - f.q * 2 * COMM; s = f[f.lato < 0]; st = np.where(~s.sim.isin(noti), 'uscito o rinominato', np.where(s.sim.isin(facili), 'facile oggi', 'non facile oggi'))
print('punti/anno (somma): comprati', round(f.usd[f.lato > 0].sum() / 100 / 6.988, 1), 'venduti', round(s.usd.sum() / 100 / 6.988, 1), '| venduti per stato', s.groupby(st).agg(n=('usd', 'size'), punti=('usd', lambda q: round(q.sum() / 100 / 6.988, 1))).to_dict('index'))
dif = (f.osc_p > .9) | (f.P1 < 10); print('venduti difficili (10%% piu mosso o sotto 10 $): %.0f%% dei venduti, %.1f punti/anno' % (100 * dif[f.lato < 0].mean(), f.usd[dif & (f.lato < 0)].sum() / 100 / 6.988))
def con(nome, w, **k):
    for e in (0, 1e-4): r(nome + (' +0,01%' if e else ''), C.gira346(*NG, nt=notte(w, e, **k), tetto=.9)[0])
z = Z.copy(); z.loc[~z.sim.isin(facili), 'giu'] = -1.; con('venduti solo se facili oggi (usciti dalla borsa vietati)', scegli(z))
z = Z.copy(); z.loc[(z.osc_p > .9) | (z.P1 < 10), 'giu'] = -1.; con('venduti difficili vietati, si passa al dopo', scegli(z))
w = f.copy(); con('difficili con prestito al 30% l anno', w, prest=np.where(dif, .30, PREST))
con('nessun venduto', f[f.lato > 0])
# chiusura non annunciata
H2, _ = M.posizioni(cal, P, impreviste=('2018-12-05',)); N, G = M.quote(M.QA)(H2); m = C.molt(N, G)
def tet(w, lim): g = np.abs(w).sum(1); return w * np.where(g > lim, lim / np.maximum(g, 1e-12), 1.0)[:, None]
C.i0 = int(np.searchsorted(cal, pd.Timestamp('2016-05-02'))); C.da = pd.Timestamp('2016-05-02'); m = C.molt(N, G); C.i0 = i0
Q3 = {'conto224': (tet(N * m[:, None], 1.9), tet(G * m[:, None], 1.9)), 'vix': H2['VIX'], 'feste': (2 * H2['20'][0], 2 * H2['20'][1])}; r('feste senza la chiusura non annunciata del 5/12/2018', C.gira346(*somma(Q3, TERZI), nt=nt, tetto=.9)[0])
# interessi dal regolamento (un giorno dopo)
df = np.array(D['debfrac']); gap = C.gap[i0:]; print('debito in punti/anno: data dello scambio %.2f, data di regolamento %.2f' % (252 * 100 * np.mean(df * .0675 / 360 * gap), 252 * 100 * np.mean(np.r_[0, df[:-1]] * .0675 / 360 * gap)))
# 2021-2024 da solo
for n, x in (('A', A), ('A +0,01%', C.gira346(*NG, nt=notte(f, 1e-4), tetto=.9)[0]), ('A +0,02%', C.gira346(*NG, nt=notte(f, 2e-4), tetto=.9)[0]), ('SPY', spy)): x4 = x['2021':]; x3 = x['2022':]; print(n, '2021-2024', misura(x4, c, spy), '| 2022-2024', {k: v for k, v in misura(x3, c, spy).items() if k in ('annuo', 'discesa', 'sharpe', 't', 'p0', 'p_a')})
# quanto e' solido «ogni anno in guadagno»: blocchi di 20 sedute ricampionati
g = np.random.default_rng(346)
for n, x in (('A', A), ('A +0,01%', C.gira346(*NG, nt=notte(f, 1e-4), tetto=.9)[0])):
    for et, v in (('2018-2024', (x - c).to_numpy()), ('senza 2020-2021', (x - c)[~x.index.year.isin([2020, 2021])].to_numpy())):
        b = np.array([np.concatenate([v[i:i + 20] for i in g.integers(0, len(v) - 20, 13)])[:252].sum() for _ in range(20000)]); print(n, et, 'probabilita che un anno qualsiasi sia in perdita oltre gli interessi %.0f%%; due anni di fila in guadagno %.0f%%; anno mediano %.1f%%' % (100 * (b <= 0).mean(), 100 * (b > 0).mean() ** 2, 100 * np.median(b)))
# a quale scarto per lato ogni anno dal 2021 resta in guadagno
for rit in (0, 1):
    for e in np.arange(0, 3.01e-4, .1e-4):
        x = C.gira346(*NG, nt=notte(f, e), tetto=.9, ritardo=rit)[0]; t = anni(x)[2022]; ol = oltre(x, c)[2022][0]
        if ol <= 0 or t <= 0: print('ritardo fondi', rit, ': il 2022 va in perdita da +%.3f%% per lato (totale %.2f, oltre interessi %.2f)' % (100 * e, t, ol)); break
