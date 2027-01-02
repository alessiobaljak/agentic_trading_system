"""Domanda 1: A, B, C e i confronti rifatti da zero, contro le serie salvate dalla prova."""
from base import *
import json
cal, P, H, P3, C = pezzi(); i0 = C.i0; idx = cal[i0:]; c = pd.Series(C.c, index=cal)[idx]; spy = P['SPY'].AC.pct_change()[idx]
Z = tavola(); f = scegli(Z); f.to_parquet(USC / 'posizioni_notte.parquet'); nt = notte(f); nt.to_csv(USC / 'notte.csv')
print('notti', len(nt), 'posizioni', len(f), 'per lato', f.groupby('lato').size().to_dict(), 'senza prezzo dopo', int(f.y.isna().sum()), 'notte usate fuori calendario', int((~nt.index.isin(cal)).sum()), 'sedute senza notte', int((~cal[i0:-1].isin(nt.index)).sum()))
S = pd.read_csv(RADICE / 'insieme/risultati_346/serie.csv.gz', index_col=0, parse_dates=True)
X = {}
for n, (q, tet, con) in {'A': (TERZI, .9, True), 'B': ({'conto224': 1.}, .9, True), 'C': (TERZI, 1.9, False), 'conto224': ({'conto224': 1.}, None, False), 'vix': ({'vix': 1.}, None, False), 'feste': ({'feste': 1.}, None, False), 'notte': ({'vix': 0.}, None, True)}.items():
    x, D = C.gira346(*somma(P3, q), nt=nt if con else None, tetto=tet); X[n] = x; r = misura(x, c, spy)
    print(n, r, 'scarto max %.1e' % (x - S[n]).abs().max(), '| notte max', round(max(D['ln']), 4), 'all apertura della notte max', round(max(D['lapre']), 4), 'giorno max', round(max(D['lg']), 4), '| punti/anno', {a: round(252 * 100 * np.mean(D[a]), 2) for a in ('spese', 'debito', 'int', 'prestito')})
    if n in 'ABC': print('   anni', anni(x)); print('   oltre interessi (somma, composto)', oltre(x, c))
print('SPY', misura(spy, c), anni(spy), 'scarto %.1e' % (spy - S.SPY).abs().max())
pd.DataFrame(X | {'SPY': spy, 'c': c}).to_csv(USC / 'serie_mie.csv')
