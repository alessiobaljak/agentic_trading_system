"""A e i confronti con ordini veri: SPY e QQQ alle 15:50 e alle 9:35 invece che ai prezzi d'asta; contro lo scarto di 0,02% che resta in più."""
from mio import *
cal, P = prezzi(); H, _ = posizioni(cal, P); C = Conto(cal, P); idx = cal[C.i0:]; c = pd.Series(C.c, index=cal)[idx]
r = {s: pd.read_csv(f'{sys.argv[1]}/min_{s}.csv', index_col=0, parse_dates=True).reindex(cal).fillna(1.0) for s in ('SPY', 'QQQ')}
def tav(col, su): a = np.ones((len(cal), 7)); [a.__setitem__((slice(None), j), r[s][col].to_numpy()) for j, s in enumerate(('SPY', 'QQQ')) if su]; return a
E0 = {'prezzi della prova': None, '15:50 e 9:35': (tav('prima_della_chiusura', 1), tav('dopo_l_apertura', 1)), 'solo 15:50': (tav('prima_della_chiusura', 1), tav('x', 0)), 'solo 9:35': (tav('x', 0), tav('dopo_l_apertura', 1))}
for n, e in E0.items():
    for v, (w, tetto, mm) in {'A': (quote(QA)(H), 1.9, 1), 'U': (quote(QU)(H), 1.9, 1), 'VIX': (H['VIX'], None, 0)}.items():
        x, i = C.gira(*w, C.molt(*w) if mm else None, tetto=tetto, esec=e); print(f"{n:20s} {v:4s}", {k: round(float(z), 4) for k, z in mis(x, c).items()}, 'margine minimo al 30%: conto /richiesto', round(float(i['min_marg']), 2), [int(y) for y, z in (x - c).groupby(x.index.year) if z.mean() <= 0])
