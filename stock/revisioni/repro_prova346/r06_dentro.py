"""Concentrazione, clima, durata delle discese, sensibilita' delle quote, margine con le regole vere, conto che cresce, interessi dal regolamento, tasse FINRA, barre al posto delle aste."""
from base import *
cal, P, H, P3, C = pezzi(); i0 = C.i0; idx = cal[i0:]; c = pd.Series(C.c, index=cal)[idx]; spy = P['SPY'].AC.pct_change()[idx]; f = pd.read_parquet(USC / 'posizioni_notte.parquet'); nt = notte(f)
NG = somma(P3, TERZI); A, D = C.gira346(*NG, nt=nt, tetto=.9)
def r(n, x): print(f"{n:62s}", {a: misura(x, c, spy).get(a) for a in ('annuo', 'discesa', 'sharpe', 't')}, 'anni', list(anni(x).values()), 'oltre', [v[0] for v in oltre(x, c).values()])
r('A', A); r('A con 0,01%', C.gira346(*NG, nt=notte(f, 1e-4), tetto=.9)[0])
# concentrazione
l = np.log1p(A); tot = l.sum(); g5 = l.nlargest(5); m = l.groupby(l.index.to_period('M')).sum(); print('5 giorni migliori', [(str(a.date()), round(100 * float(A[a]), 1)) for a in g5.index], 'quota del guadagno %.1f%%' % (100 * g5.sum() / tot), '| 3 mesi migliori', m.nlargest(3).round(3).to_dict(), 'quota %.1f%%' % (100 * m.nlargest(3).sum() / tot))
for y in range(2018, 2025): print(y, 'quota del guadagno (log) %.1f%%' % (100 * l[l.index.year == y].sum() / tot), end='; ')
e = np.cumprod(1 + A.to_numpy()); pk = np.maximum.accumulate(e); sotto = e < pk; n = mx = 0; fine = None
for i, s in enumerate(sotto):
    n = n + 1 if s else 0
    if n > mx: mx, fine = n, A.index[i]
print('\nsedute sotto il massimo: la piu lunga', mx, 'fino al', fine.date(), '| giorni in guadagno %.1f%%' % (100 * (A > 0).mean()), 'peggior giorno', round(100 * A.min(), 2), A.idxmin().date(), '| Sortino', round(float((A - c).mean() / np.sqrt((np.minimum(A - c, 0) ** 2).mean()) * 252 ** .5), 2))
mg = (1 + A).groupby(A.index.to_period('M')).prod() - 1; ms = (1 + spy).groupby(spy.index.to_period('M')).prod() - 1; print('mesi in guadagno', round(100 * float((mg > 0).mean()), 1), 'dal 2021', round(100 * float((mg['2021':] > 0).mean()), 1), 'mese peggiore', round(100 * mg.min(), 1), mg.idxmin(), '| nei 20 mesi peggiori dello SPY: A media', round(100 * float(mg[ms.nsmallest(20).index].mean()), 2), 'SPY', round(100 * float(ms.nsmallest(20).mean()), 2))
# clima: SPY sopra/sotto la media a 200 giorni di ieri, e laterale se entro il 3%
p = P['SPY'].AC; d = (p / p.rolling(200).mean() - 1).shift(1)[idx]; cl = np.where(d > .03, 'rialzo', np.where(d < -.03, 'ribasso', 'laterale'))
for k in ('rialzo', 'laterale', 'ribasso'): q = cl == k; print(k, int(q.sum()), 'giorni: A %.1f punti base al giorno, SPY %.1f, notte %.1f' % (1e4 * A[q].mean(), 1e4 * spy[q].mean(), 1e4 * nt.pl.reindex(cal).shift(1)[idx][q].mean()))
# beta
z = nt.pl.reindex(cal).shift(1)[idx].fillna(0); print('beta di A con SPY', round(float(np.cov(A, spy)[0, 1] / spy.var()), 2), 'beta della notte', round(float(np.cov(z, spy)[0, 1] / spy.var()), 3), 'guadagno della notte in punti/anno', round(252 * 100 * z.mean(), 2))
r('borsa di A senza notte', C.gira346(*NG, tetto=.9)[0])
# notti oltre il 200%
lap, ln = np.array(D['lapre']), np.array(D['ln']); print('comprato piu venduto: all apertura della notte max %.4f, al mattino max %.4f, notti oltre 1,9: %d, oltre 2: %d; di giorno max %.4f' % (lap.max(), ln.max(), int((lap > 1.9).sum()), int((lap > 2).sum()), max(D['lg'])), '| debito medio %.3f, massimo %.3f del conto, notti a debito %.0f%%' % (np.mean(D['debfrac']), max(D['debfrac']), 100 * np.mean(np.array(D['debfrac']) > 0)))
# margine di mantenimento con le soglie di Alpaca: fondi 30%, comprati 25% (e 30%), venduti max(5$ a quota, 30%)
v = f.assign(ms=np.where(f.lato < 0, np.maximum(5 * f.q, .30 * f.val), 0), ml=np.where(f.lato > 0, .30 * f.val, 0), m100=np.where(f.P1 < 5, 1, 0)).groupby('g')[['ms', 'ml']].sum() / 1e4; v = v.reindex(cal).shift(1).loc[idx].fillna(0); N, G = NG; gn = np.minimum(np.abs(N).sum(1), .9)[i0:]; req = v.ms + v.ml + .3 * gn; print('margine richiesto (fondi e comprati 30%%, venduti max(5 $, 30%%)): medio %.3f, massimo %.3f del conto il %s; iniziale al 50%%: massimo %.3f' % (req.mean(), req.max(), req.idxmax().date(), lap.max() / 2))
# sensibilita'
for q in (.72, .81, .99, 1.08): x, d = C.gira346(*NG, nt=nt, tetto=q); r(f"tetto della borsa {q} (somma max {max(d['lapre']):.2f})", x)
for q in (.8, .9, 1.1): w = scegli(tavola(), fetta=200 * q); x, d = C.gira346(*NG, nt=notte(w), tetto=.9); r(f"quota della notte {q} (fetta {200*q:.0f} $, somma max {max(d['lapre']):.2f})", x)
for n in (20, 30): w = scegli(tavola(), fetta=5000 / n, n=n); r(f"{n} titoli per lato", C.gira346(*NG, nt=notte(w), tetto=.9)[0])
for s in ({'conto224': .4, 'vix': .3, 'feste': .3}, {'conto224': .2667, 'vix': .3667, 'feste': .3667}, {'conto224': .3, 'vix': .4, 'feste': .3}, {'conto224': .3, 'vix': .3, 'feste': .4}): r('quote ' + str(s), C.gira346(*somma(P3, s), nt=nt, tetto=.9)[0])
# realismo
r('FINRA anche sulla notte (0,000166 $ a quota)', C.gira346(*NG, nt=notte(f, finra=.000166), tetto=.9)[0])
w = f.copy(); w['y'] = w.yb; r('barre al posto delle aste', C.gira346(*NG, nt=notte(w), tetto=.9)[0])
w = scegli(tavola(), intere=False); r('a frazioni, senza filtro di prezzo', C.gira346(*NG, nt=notte(w), tetto=.9)[0])
for K in (3e4, 1e5): w = scegli(tavola(), fetta=K / 50); x, d = C.gira346(*NG, nt=notte(w, capitale=K), tetto=.9); r(f"conto da {K:.0f} $ (fetta {K/50:.0f} $, somma max {max(d['lapre']):.2f})", x); r(f"   con 0,01% in piu", C.gira346(*NG, nt=notte(w, 1e-4, capitale=K), tetto=.9)[0])
for pr in (0., .1, .2, .5): r(f"prestito dei venduti {100*pr:.0f}%", C.gira346(*NG, nt=notte(f, prest=pr), tetto=.9)[0])
