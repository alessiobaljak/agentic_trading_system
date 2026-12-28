"""Prova 206: test brevi su dati finti."""
import numpy as np, pandas as pd
from stock.ricerca.prova_206 import conto as K, eventi as V, prova as P


def finti(n=600, k=40, seme=1):
    rng = np.random.default_rng(seme)
    C = 20 * np.exp(np.cumsum(rng.normal(0, .02, (n, k)), axis=0)); Q = rng.uniform(5e4, 2e5, (n, k))
    return C, Q


def tavole(C, Q):
    B = np.isfinite(C); G = pd.DataFrame(C)
    mediana = pd.DataFrame(C * Q).rolling(20).median().shift(1).to_numpy(); anno = G.shift(1)
    return B, G.shift(1).to_numpy(), mediana, (anno / anno.shift(252) - 1).to_numpy()


def test_i_dati_dopo_l_ingresso_non_cambiano_la_scelta():
    C, Q = finti(); i = 400
    C2, Q2 = C.copy(), Q.copy()
    C2[i + 1:] *= np.random.default_rng(9).uniform(.1, 10, C2[i + 1:].shape); Q2[i:] *= 7; C2[i] *= 3; C2[i + 1:, 3] = np.nan
    f = lambda c, q: V.filtri(pd.Series(c[:, 0]), pd.Series(c[:, 0]), pd.Series(q[:, 0]), i)
    assert f(C, Q) == f(C2, Q2)
    L = [dict(e=i, col=j, costo=.0005, cancellato=False) for j in range(5)]
    scelte = []
    for c, q in ((C, Q), (C2, Q2)):
        B, prima, mediana, ret = tavole(c, q)
        for r in (None, ret):
            scelte.append([x["col"] for x in P.scegli(L, np.random.default_rng(206), B, prima, mediana, None, r)])
    assert scelte[0] == scelte[2] and scelte[1] == scelte[3] and len(scelte[0]) == 5


def test_compra_a_E_vende_dopo_H_con_peso_4_per_cento():
    n = 30; P_ = np.column_stack([np.r_[np.full(10, 100.0), np.linspace(100, 120, 11), np.full(9, 120.0)]]); M = np.full(n, 50.0); B = np.ones((n, 1), bool)
    ev = [dict(e=10, col=0, costo=0.0, cancellato=False)]
    r, a, o, peso = K.simula(ev, P_, B, K.uscite(B), M, 10)
    assert o[0]["e"] == 10 and o[0]["x"] == 20 and not o[0]["sparito"]
    assert r[:10].max() == 0 and a[10] == 1 and a[20] == 0 and peso <= 0.05 + 1e-9                  # nessun acquisto prima di E
    assert abs(np.prod(1 + r[11:]) - 1.008) < 0.0002                                                # il 4% sale del 20%: circa +0,8% sul conto


def test_titolo_sparito_venduto_la_seduta_dopo_l_ultima_barra_e_meno_30():
    n = 40; C = np.full((n, 1), 10.0); C[16:] = np.nan; C[35:] = 500.0                              # poi il simbolo riparte: è un'altra società
    B = np.isfinite(C); P_ = pd.DataFrame(C).ffill().to_numpy(); M = np.full(n, 50.0); ev = [dict(e=5, col=0, costo=0.0, cancellato=True)]
    r, a, o, _ = K.simula(ev, P_, B, K.uscite(B), M, 25)
    assert o[0]["sparito"] and o[0]["x"] == 16 and abs(o[0]["valore_uscita"] - 10) < 1e-9 and a[16] == 0
    r2, _, o2, _ = K.simula(ev, P_, B, K.uscite(B), M, 25, taglio=0.30)
    assert abs(o2[0]["valore_uscita"] - 7) < 1e-9 and abs((np.prod(1 + r2) - np.prod(1 + r)) + 0.04 * 0.3) < 1e-4


def test_niente_debito_e_un_titolo_non_si_raddoppia():
    C, _ = finti(n=200, k=40); B = np.ones(C.shape, bool); M = np.full(200, 50.0)
    ev = [dict(e=10 + j, col=j, costo=.0015, cancellato=False) for j in range(40)] + [dict(e=60, col=0, costo=.0015, cancellato=False)]
    r, a, o, peso = K.simula(ev, C, B, K.uscite(B), M, 150)
    assert a.max() == 40 and len(o) == 40 and np.isfinite(r).all()                                  # il conto asserisce dentro che l'indice non va mai sotto zero
