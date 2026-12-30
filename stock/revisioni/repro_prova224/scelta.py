"""Quanto pesa la scelta delle tre a turno: le 165 terne, la scelta fatta senza guardare i rendimenti, le due metà, gli anni prima del 2016."""
from mio import *
import itertools
from concurrent.futures import ProcessPoolExecutor
cal, P = prezzi(); H, _ = posizioni(cal, P); C = Conto(cal, P); idx = cal[C.i0:]; c = pd.Series(C.c, index=cal)[idx]; spy = P['SPY'].AC.pct_change()[idx]
def fai(q, H_=None): N, G = quote(q)(H_ or H); return C.gira(N, G, C.molt(N, G))[0]
def terna(t): return fai({k: (1 / 3 if k in t else 1 / 8) for k in UNDICI})
def prima(cosa):
    imp = {'2004-06-11', '2007-01-02', '2012-10-29', '2012-10-30'}
    for da, fine, fondo in (('2008-06-02', '2015-12-31', ['60', '61', '96', '153', 'VIX']), ('2011-06-01', '2015-12-31', ['50', '60', '61', '96', '153', 'VIX'])):
        ini = '2008-03-03' if da[:4] == '2008' else '2011-02-28'
        ok = cal[cal <= fine]; P1 = {s: d.loc[ok] for s, d in P.items()}; H1, _ = posizioni(ok, P1, epu_pesi=pd.Series({ok[-1]: 0.0}), inizio=ini, impreviste=imp); K = Conto(ok, P1, da=da)
        i1 = ok[K.i0:]; c1 = pd.Series(K.c, index=ok)[i1]; s1 = P1['SPY'].AC.pct_change()[i1]; tut = fondo + ['20', '35', '88']
        A = {**{k: 1 / len(fondo) for k in fondo}, **{k: 1 / 3 for k in ('20', '35', '88')}}; U = {k: 1 / len(tut) for k in tut}
        for n, q in (('a turni', A), ('parti uguali', U)):
            N, G = quote(q)(H1); x = K.gira(N, G, K.molt(N, G))[0]; print(da, n, {a: round(float(v), 3) for a, v in mis(x, c1).items()}, 'anni in perdita', [int(y) for y, z in (x - c1).groupby(x.index.year) if z.mean() <= 0])
        x = K.gira(*H1['VIX'], tetto=None)[0]; print(da, 'VIX', {a: round(float(v), 3) for a, v in mis(x, c1).items()}); print(da, 'SPY', {a: round(float(v), 3) for a, v in mis(s1, c1).items()})
if __name__ == '__main__':
    if sys.argv[1] == 'prima': prima(0); sys.exit()
    T = list(itertools.combinations(UNDICI, 3))
    with ProcessPoolExecutor(4) as ex: X = dict(zip(T, ex.map(terna, T)))
    U = fai({k: 1 / 11 for k in UNDICI}); vix = C.gira(*H['VIX'], tetto=None)[0]; mu, mv, ms = mis(U, c), mis(vix), mis(spy)
    R = pd.DataFrame({'+'.join(t): mis(x, c) for t, x in X.items()}).T; a = '20+35+88'; k1 = idx.year <= 2020
    R['sh1'] = [mis(x[k1], c[k1])['sharpe'] for x in X.values()]; R['sh2'] = [mis(x[~k1], c[~k1])['sharpe'] for x in X.values()]
    R['c1'] = (R.annuo > ms['annuo']) & (R.discesa >= ms['discesa']); R['c2'] = ((R.annuo > mv['annuo']) & (R.discesa >= mv['discesa'])) | ((R.annuo >= mv['annuo']) & (R.discesa - mv['discesa'] >= .05))
    R['c3'] = (R.annuo > mu['annuo']) & (R.sharpe > mu['sharpe']) & (R.discesa >= mu['discesa'])
    print('A', R.loc[a].to_dict()); print('mediane', R[['annuo', 'discesa', 'sharpe', 'sh1', 'sh2']].median().round(3).to_dict(), 'U', {k: round(float(v), 3) for k, v in mu.items()})
    for q in ('annuo', 'discesa', 'sharpe', 'sh1', 'sh2'): print(q, 'percentile di A', round((R[q] < R.loc[a, q]).mean() * 100, 1))
    print('quante terne passano c1, c2, c3', R[['c1', 'c2', 'c3']].sum().to_dict(), 'tutte e tre', int(R[['c1', 'c2', 'c3']].all(axis=1).sum()), 'c2:', list(R.index[R.c2]))
    print('migliori', R.sharpe.nlargest(5).round(3).to_dict()); print('correlazione dei ranghi fra le due metà', round(R.sh1.corr(R.sh2, method='spearman'), 2), '| migliore della prima metà', R.sh1.idxmax(), 'nella seconda al percentile', round((R.sh2 < R.sh2[R.sh1.idxmax()]).mean() * 100), 'Sharpe', round(R.sh2[R.sh1.idxmax()], 3), 'mediana', round(R.sh2.median(), 3))
    n = pd.Series({k: np.mean([k in s.split('+') for s in R.sharpe.nlargest(33).index]) for k in UNDICI}); print('presenza nel quinto migliore', n.round(2).to_dict())
