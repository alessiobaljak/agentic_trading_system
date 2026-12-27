"""Test della prova 201: python3 -m pytest stock/ricerca/prova_201/test_prova201.py -q"""
import numpy as np, pytest
from stock.ricerca.prova_200 import base as K
from stock.ricerca.prova_201 import prova as P

pytestmark = pytest.mark.skipif(not (K.D / "ord").exists(), reason="mancano i dati in dati/p200")


@pytest.fixture(scope="module")
def D():
    return P.Dati()


def test_dati_successivi_non_cambiano_il_segnale(D):
    T = D.T; taglio = int(T.cal.searchsorted(np.datetime64("2022-06-15")))
    prima = [x for x in D.eventi(0.03, True) if x[0] <= taglio]
    rng = np.random.default_rng(1); n = len(T.cal) - taglio - 1
    salva = {k: getattr(T, k).copy() for k in ("C", "V", "AP", "DIV", "spy", "pff")}
    T.C[taglio + 1:] *= rng.uniform(0.5, 1.5, (n, T.C.shape[1])); T.V[taglio + 1:] *= 0.01; T.AP[taglio + 1:] *= 0.7
    T.spy[taglio + 1:] *= rng.uniform(0.8, 1.2, n); T.pff[taglio + 1:] *= rng.uniform(0.8, 1.2, n)
    E = P.Dati.__new__(P.Dati); vecchio = K.Tavola
    K.Tavola = lambda: _ricalcolata(T)
    try: E.__init__()
    finally:
        K.Tavola = vecchio
        for k, v in salva.items(): setattr(T, k, v)
    assert prima and [x for x in E.eventi(0.03, True) if x[0] <= taglio] == prima


def _ricalcolata(T):
    """Rifà mediana e chiusura precedente sui dati cambiati."""
    import copy, pandas as pd
    U = copy.copy(T); U.prima = np.full_like(T.C, np.nan); U.prima[1:] = T.C[:-1]
    U.med = pd.DataFrame(np.where(T.B, T.C * np.nan_to_num(T.V), 0.0)).rolling(60).median().shift(1).to_numpy()
    return U


def test_entrata_il_giorno_dopo_con_la_spesa(D):
    o = D.ordini(D.eventi(0.03, True))[0]
    s = P.corsa(D, o, 10, 0.005)
    for p in s[3][:50]:
        assert str(D.T.cal[p["e"] - 1].date()) == p["evento"] and np.isclose(p["pagato"], p["prezzo"] * 1.005)
    assert s[2].max() <= 10


def test_sesta_condizione_toglie_le_dieci_migliori():
    import pandas as pd
    t = pd.DataFrame(dict(dollari=[100.0] * 10 + [-1.0] * 5))
    assert P.sesta(t) == -5.0
