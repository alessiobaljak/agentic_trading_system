"""Sensibilità di A (e U) a quote, finestra del moltiplicatore, tetto, regole vere del conto; quanto spesso serve potere d'acquisto; margine al 30%."""
from mio import *
from concurrent.futures import ProcessPoolExecutor
cal, P = prezzi(); H, _ = posizioni(cal, P); C = Conto(cal, P); idx = cal[C.i0:]; c = pd.Series(C.c, index=cal)[idx]; spy = P['SPY'].AC.pct_change()[idx]
T3 = ('20', '35', '88')
def molt(N, G, w=63, lag=2):
    rn = np.vstack([np.zeros(7), C.O[1:] / C.C[:-1] - 1]); ri = C.C / C.O - 1; lib = (1 + (N * rn).sum(1)) * (1 + (G * ri).sum(1)) - 1; s = (1 + rn[:, 0]) * (1 + ri[:, 0]) - 1; m = np.ones(C.T)
    for d in range(w, C.T - lag):
        if cal[d].month != cal[d + 1].month and cal[d] >= pd.Timestamp('2016-04-01'): m[d + lag:] = s[d - w:d].std(ddof=1) / lib[d - w:d].std(ddof=1)
    return m
def uno(a):
    nome, q, km, kg = a; N, G = quote(q)(H); m = np.ones(C.T) if km == 'uno' else molt(N, G, **km); x, r = C.gira(N, G, m, **kg); return nome, {k: float(v) for k, v in mis(x, c).items()}, r, [int(y) for y, z in (x - c).groupby(x.index.year) if z.mean() <= 0]
def Q(t=1.0, f=1.0, solo=None): return {k: (t * (1 if solo in (None, k) else 1 / t) / 3 if k in T3 else f / 8) for k in UNDICI}
casi = [('A', QA, {}, {}), ('U', QU, {}, {})]
for z in (.8, .9, 1.1, 1.2):
    casi += [(f'quota a turno x{z}', Q(t=z), {}, {}), (f'quota del fondo x{z}', Q(f=z), {}, {}), (f'finestra {round(63 * z)}', QA, {'w': round(63 * z)}, {}), (f'm x{z} (fisso)', {k: v * z for k, v in QA.items()}, {}, {})]
casi += [('finestra 21', QA, {'w': 21}, {}), ('finestra 126', QA, {'w': 126}, {}), ('tetto 1,5', QA, {}, {'tetto': 1.5}), ('tetto 1,7', QA, {}, {'tetto': 1.7}), ('tetto 2,0', QA, {}, {'tetto': 2.0}), ('m = 1', QA, 'uno', {}),
         ('ordini sotto 1 $ saltati', QA, {}, {'soglia': 1.0}), ('ordini sotto 100 $ saltati', QA, {}, {'soglia': 100.0}), ('ordini sotto 300 $ saltati', QA, {}, {'soglia': 300.0}), ('prestito corti 0', QA, {}, {'prestito': 0.0}), ('debito 8%', QA, {}, {'debito': 0.08}), ('spese x3', QA, {}, {'k': 3.0}), ('spese x4', QA, {}, {'k': 4.0}), ('corti a frazioni', QA, {}, {'interi': False}), ('capitale fermo a 10.000 (corti)', QA, {}, {})]
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex:
        for n, m, r, a in ex.map(uno, casi[:-1]): print(f"{n:32s} {m['annuo']*100:6.2f} {m['discesa']*100:7.2f} {m['sharpe']:.3f} perdita {a} giornata {r['giornata']} potere {r['potere']} ordini {r['n_ordini']}")
