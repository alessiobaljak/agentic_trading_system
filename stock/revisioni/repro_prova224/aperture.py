"""Aperture strane di Yahoo sui fondi piccoli: quanto pesano su A (il conto riporta le quote a ogni apertura)."""
from mio import *
cal, P = prezzi(); H, _ = posizioni(cal, P); C = Conto(cal, P); idx = cal[C.i0:]; c = pd.Series(C.c, index=cal)[idx]
rn = C.O[1:] / C.C[:-1] - 1; ri = C.C[1:] / C.O[1:] - 1; rn, ri = rn[C.i0 - 1:], ri[C.i0 - 1:]
for j, s in enumerate(ST):
    tot = np.std((1 + rn[:, j]) * (1 + ri[:, j]) - 1); k = (abs(rn[:, j]) > 4 * tot) & (abs(ri[:, j] + rn[:, j]) < .5 * abs(rn[:, j])); print(s, 'correlazione notte-seduta', round(np.corrcoef(rn[:, j], ri[:, j])[0, 1], 2), 'aperture strane', int(k.sum()), [(str(idx[i].date()), round(rn[i, j] * 100, 1), round(ri[i, j] * 100, 1)) for i in np.flatnonzero(k)[:6]])
for n, js in (('prova', []), ('UUP e DBC: apertura = chiusura prima', [5, 6]), ('TLT GLD DBC UUP IEF: apertura = chiusura prima', [2, 3, 4, 5, 6])):
    K = Conto(cal, P); K.O = K.O.copy()
    for j in js: K.O[1:, j] = K.C[:-1, j]
    r = {}
    for v, q in (('A', QA), ('U', QU)): N, G = quote(q)(H); r[v] = {a: round(float(b), 4) for a, b in mis(K.gira(N, G, K.molt(N, G))[0], c).items()}
    print(n, r)
