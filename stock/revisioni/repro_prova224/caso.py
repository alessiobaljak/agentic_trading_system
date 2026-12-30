"""Condizione 8b rifatta con numeri di scorrimento diversi per ognuna delle tre (la prova ne usa uno solo per giro) e interessi dal regolamento."""
from mio import *
from concurrent.futures import ProcessPoolExecutor
cal, P = prezzi(); H, _ = posizioni(cal, P); C = Conto(cal, P); idx = cal[C.i0:]; c = pd.Series(C.c, index=cal)[idx]; T3 = ('20', '35', '88'); L = C.T - C.i0
def giro(a):
    seme, uguale = a; g = np.random.default_rng(seme); n0 = int(g.integers(63, L - 63)); K = dict(H)
    for k in T3:
        n = n0 if uguale else int(g.integers(63, L - 63)); K[k] = tuple(np.vstack([z[:C.i0], np.roll(z[C.i0:], n, axis=0)]) for z in H[k])
    N, G = quote(QA)(K); r = mis(C.gira(N, G, C.molt(N, G))[0], c); return r['sharpe'], r['annuo'], r['discesa']
if __name__ == '__main__':
    N, G = quote(QA)(H); m = C.molt(N, G); a = mis(C.gira(N, G, m)[0], c); print('A', a); x, r = C.gira(N, G, m, regolamento=True); print('interessi dal regolamento', mis(x, c), 'debito', round(r['debito'], 2))
    with ProcessPoolExecutor(4) as ex:
        for u in (True, False):
            R = np.array(list(ex.map(giro, [(s + 1000, u) for s in range(200)]))); print('stesso scorrimento' if u else 'scorrimenti diversi', 'percentile Sharpe', (R[:, 0] < a['sharpe']).mean() * 100, 'mediane', np.median(R, 0).round(3), 'massimo Sharpe', R[:, 0].max().round(3))
