"""La 56 con l'indice dei giornali com'era pubblicato quel venerdì (ALFRED, file per giorno in argv[1]) e il suo effetto su A e U."""
from mio import *
import os
cal, P = prezzi(); w = pesi56(cal); cart = sys.argv[1]
def dz(e, c):
    l = np.log(e.rolling(5).mean())
    def zz(c): x = np.array([l.get(c - pd.Timedelta(days=7 * k), np.nan) for k in range(156)]); return (x[0] - x.mean()) / x.std(ddof=1)
    return zz(c) - zz(c - pd.Timedelta(days=28))
v, rit, manca = w.copy(), [], 0
for d in w.index:
    f = f'{cart}/{d.date()}.csv'
    if not os.path.exists(f): manca += 1; continue
    e = pd.read_csv(f, index_col=0, parse_dates=True).iloc[:, 0]; e = pd.to_numeric(e, errors='coerce').dropna(); e = e[e > 0].asfreq('D').interpolate()
    c = min(d - pd.Timedelta(days=1), e.index[-1]); rit.append((d - e.index[-1]).days); z = dz(e, c); v[d] = w[d] if not np.isfinite(z) else (0.0 if z > 1 else 1.0)
print('decisioni', len(w), 'file mancanti', manca, 'ultimo dato noto, giorni prima dell\'ordine', pd.Series(rit).value_counts().sort_index().to_dict(), 'fuori nella prova', int((w == 0).sum()), 'fuori con i dati di allora', int((v == 0).sum()), 'decisioni diverse', int((v != w).sum()))
C = Conto(cal, P); idx = cal[C.i0:]; c = pd.Series(C.c, index=cal)[idx]
for n, pesi in (('indice di oggi (prova)', w), ('indice di allora', v), ('allora, ordine una settimana dopo', v.shift(1).fillna(1.0)), ('56 sempre dentro', w * 0 + 1)):
    H, _ = posizioni(cal, P, epu_pesi=pesi); r = {'56 sola': mis(C.gira(*H['56'], tetto=None)[0], c)}
    for k, q in (('A', QA), ('U', QU)): N, G = quote(q)(H); x = C.gira(N, G, C.molt(N, G))[0]; r[k] = mis(x, c); r[k]['neg'] = [int(y) for y, z in (x - c).groupby(x.index.year) if z.mean() <= 0]
    print(n, {k: {a: (b if isinstance(b, list) else round(float(b), 4)) for a, b in z.items()} for k, z in r.items()})
