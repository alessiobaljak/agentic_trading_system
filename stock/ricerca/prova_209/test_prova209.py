"""Prova 209: test brevi su dati finti (nessun rendimento)."""
import numpy as np, pandas as pd
from stock.ricerca.prova_206.conto import uscite
from stock.ricerca.prova_209 import conto as K, eventi as V, operazioni as O, prova as P


def test_rapporto_vicino_a_stock_split():
    assert V.cerca_rapporto("the Board approved a four-for-one stock split", 4)
    assert V.cerca_rapporto("a 3-for-2 stock split of the common stock", 1.5)
    assert V.cerca_rapporto("a three-for-two stock split", 1.5)
    assert V.cerca_rapporto("a four-for-one stock split", 2) is None
    assert V.cerca_rapporto("a 14-for-1 stock split", 4) is None
    assert V.cerca_rapporto("stock split. " + "x " * 300 + "two-for-one", 2) is None


def test_il_filtro_non_guarda_dopo_la_seduta_di_deposito():
    g = pd.Series(np.linspace(20, 40, 100)); q = pd.Series(np.full(100, 1e6)); g2, q2 = g.copy(), q.copy(); g2[71:] = 1; q2[71:] = 0
    assert O.filtro(g, q, 70) == O.filtro(g2, q2, 70)
    assert np.isnan(O.filtro(g, q, 61)[1]) and not np.isnan(O.filtro(g, q, 62)[1])


def test_annuncio_con_intenzione_clausola_e_raggruppamento():
    assert V.cerca_annuncio("The Board intends to implement a stock split.", 4)
    assert V.cerca_annuncio("The Board approved a forward split of the shares", 4)
    assert V.cerca_annuncio("In the event of any stock split approved by the Board, awards are adjusted.", 4) is None
    assert V.cerca_annuncio("In the event of a four-for-one stock split", 4)
    assert V.cerca_annuncio("The Board approved a reverse stock split", 4) is None
    assert V.cerca_annuncio("The stock split of 2011.", 4) is None


def test_il_conto_compra_all_entrata_vende_all_uscita_e_tiene_il_tetto():
    n = 30; P_ = np.column_stack([np.r_[np.full(10, 100.0), np.linspace(100, 120, 11), np.full(9, 120.0)]]); M = np.full(n, 50.0); B = np.ones((n, 1), bool)
    r, a, o, peso = K.simula([dict(e=10, x=20, col=0, costo=0.0)], P_, B, uscite(B), M)
    assert o[0]["x"] == 20 and a[10] == 1 and a[20] == 0 and r[:10].max() == 0 and peso <= 0.125 + 1e-9
    assert abs(np.prod(1 + r[11:]) - 1.02) < 0.0005                    # il 10% sale del 20%: circa +2% sul conto


def test_i_candidati_a_caso_non_guardano_dopo_la_seduta_di_deposito():
    rng = np.random.default_rng(1); n, k = 400, 60; C = 30 * np.exp(np.cumsum(rng.normal(0, .02, (n, k)), axis=0)) + 20
    x = [dict(dep=300, ent=301, col=0, mediana=float(np.median(C[238:301, 0] * 1e6)))]
    def fai(C):
        P.T.update(P=C, G=C, B=np.isfinite(C), primo=np.zeros(k, int), pool=np.arange(k), mediana=pd.DataFrame(C * 1e6).rolling(63).median().to_numpy())
        return P.candidati(x)[0].tolist()
    C2 = C.copy(); C2[302:] *= 5
    assert fai(C) == fai(C2) and 0 not in fai(C)
