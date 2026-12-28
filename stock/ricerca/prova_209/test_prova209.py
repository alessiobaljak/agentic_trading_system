"""Prova 209: test brevi su dati finti (nessun rendimento)."""
import numpy as np, pandas as pd
from stock.ricerca.prova_209 import eventi as V, operazioni as O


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
