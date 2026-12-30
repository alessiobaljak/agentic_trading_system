"""Le condizioni di A con la 56 rifatta sui valori di allora (file ALFRED in argv[1])."""
import sys; sys.path[:0] = ['/home/user/agentic_trading_system']
from mio import *
import itertools
from concurrent.futures import ProcessPoolExecutor
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.giudizio import giudizio
cal, P = prezzi(); w = pesi56(cal); v = w.copy()
def dz(e, c):
    l = np.log(e.rolling(5).mean())
    def zz(c): x = np.array([l.get(c - pd.Timedelta(days=7 * k), np.nan) for k in range(156)]); return (x[0] - x.mean()) / x.std(ddof=1)
    return zz(c) - zz(c - pd.Timedelta(days=28))
for d in w.index:
    e = pd.to_numeric(pd.read_csv(f'{sys.argv[1]}/{d.date()}.csv', index_col=0, parse_dates=True).iloc[:, 0], errors='coerce').dropna(); e = e[e > 0].asfreq('D').interpolate(); z = dz(e, min(d - pd.Timedelta(days=1), e.index[-1])); v[d] = w[d] if not np.isfinite(z) else float(not z > 1)
H, _ = posizioni(cal, P, epu_pesi=v); C = Conto(cal, P); idx = cal[C.i0:]; c = pd.Series(C.c, index=cal)[idx]; spy = P['SPY'].AC.pct_change()[idx]
def rit(a): b = np.zeros_like(a); b[1:] = a[:-1]; return b
def fai(q, ritardo=False, k=1.0):
    N, G = quote(q)(H); m = C.molt(N, G)
    if ritardo: N, G, m = rit(N), rit(G), np.r_[1.0, m[:-1]]
    return C.gira(N, G, m, k=k)[0]
QB = {k: .25 / n for n, z in ((6, ['50', '56', '60', '96', '116', 'VIX']), (2, ['61', '153']), (2, ['20', '88']), (1, ['35'])) for k in z}
def sh(t): return mis(fai({k: (1 / 3 if k in t else 1 / 8) for k in UNDICI}), c)['sharpe']
if __name__ == '__main__':
    A, B, U, V = fai(QA), fai(QB), fai(QU), C.gira(*H['VIX'], tetto=None)[0]; Cc = pd.read_csv('/home/user/agentic_trading_system/stock/insieme/risultati_224/serie.csv.gz', index_col=0, parse_dates=True).C; f = lambda x, k=slice(None): {a: round(float(z), 4) for a, z in mis(x, c.reindex(x.index)).items()}
    print('A', f(A), 'U', f(U)); lo, hi = .05, 2.
    for _ in range(25): me = (lo + hi) / 2; lo, hi = (me, hi) if mis(C.gira(H['VIX'][0] * me, H['VIX'][1] * me, tetto=None)[0])['discesa'] >= mis(A)['discesa'] else (lo, me)
    print('4: VIX per', round(lo, 3), f(C.gira(H['VIX'][0] * lo, H['VIX'][1] * lo, tetto=None)[0]))
    s = [E.sharpe(x - c) for x in (A, B, Cc)]; sd = [E.sharpe(x - spy) for x in (A, B, Cc)]; a = E.esame(A, confronto=spy, contanti=c, sharpe_versioni=s, n_versioni=3); b = E.esame(A - spy, sharpe_versioni=sd, n_versioni=3)
    print('5:', round(a['confronto_spy']['probabilita_di_battere_lo_spy'], 3), round(b['esame']['sconto']['probabilita'], 3), '6:', giudizio(a)['scritta'], round(a['in_vigore']['t_robusto'], 2))
    print('7a', f(fai(QA, True)), f(fai(QU, True)), '7b', f(fai(QA, k=2.)), f(fai(QU, k=2.))); r = (A - U).rolling(60).sum(); i = int(np.nanargmax(r)); ep = idx[i - 59:i + 1]; print('7c', ep[0].date(), f(A.drop(ep)), f(U.drop(ep)), f(spy.drop(ep)))
    with ProcessPoolExecutor(4) as ex: R = np.array(list(ex.map(sh, itertools.combinations(UNDICI, 3))))
    print('8a percentile', round((R < mis(A, c)['sharpe'] - 1e-12).mean() * 100, 1))
