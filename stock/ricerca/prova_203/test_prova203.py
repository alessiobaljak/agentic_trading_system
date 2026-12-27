"""Test brevi della prova 203 (dati finti): PYTHONDONTWRITEBYTECODE=1 python3 -m pytest stock/ricerca/prova_203/test_prova203.py -q -p no:cacheprovider"""
import numpy as np
import pandas as pd

from stock.ricerca.prova_203 import prova as P


def finti():
    cal = pd.bdate_range("2016-01-01", "2024-12-31")
    rng = np.random.default_rng(1)
    E = rng.normal(0.0002, 0.01, (len(cal), 30))
    spy = rng.normal(0.0004, 0.01, len(cal))
    prova = np.repeat(np.arange(15), 2)
    return cal, E, spy, prova


def test_dal_primo_gennaio_in_poi_non_cambia_la_scelta():
    cal, E, spy, prova = finti()
    for anno in (2019, 2024):
        m = cal >= pd.Timestamp(anno, 1, 1)
        E2, s2 = E.copy(), spy.copy()
        E2[m] = np.random.default_rng(2).normal(0.01, 0.05, E2[m].shape)
        s2[m] = -s2[m]
        a, b = P.passato(E, cal, spy, anno), P.passato(E2, cal, s2, anno)
        for beta in (None, 0.3):
            ia, _ = P.scegli(a, prova, 10, beta)
            ib, _ = P.scegli(b, prova, 10, beta)
            assert ia == ib and ia
            assert np.allclose(P.pesi_e_leva(a, ia)[0], P.pesi_e_leva(b, ib)[0]) and P.pesi_e_leva(a, ia)[1] == P.pesi_e_leva(b, ib)[1]
        assert len({prova[j] for j in ia}) == len(ia)          # una colonna per prova


def test_strategia_rifatta_conta_una_volta():
    cal, E, spy, prova = finti()
    E[:, 2] = E[:, 0] + np.random.default_rng(3).normal(0, 0.0005, len(cal))       # prova 1 = quasi la stessa della prova 0
    prese, saltate = P.senza_doppioni(E, [0, 2, 4], 2)
    assert prese == [0, 4] and saltate == [(2, 0)]


def test_tipo_i_contanti_si_tolgono_una_volta_sola():
    g = pd.bdate_range("2020-01-01", periods=3)
    c = pd.Series(0.0001, index=g)
    x = pd.Series([0.0001, 0.0101, np.nan], index=g)
    assert np.allclose(P.oltre(x, c, "sul conto").iloc[:2], [0.0, 0.01]) and np.isnan(P.oltre(x, c, "sul conto").iloc[2])
    assert P.oltre(x, c, "oltre").equals(x)


def test_conto_debito_solo_sulla_parte_oltre_uno():
    Ea, w = np.array([[0.01], [0.0]]), np.array([1.0])
    c, spy, gc = np.array([0.0001, 0.0001]), np.array([0.02, 0.0]), np.array([1.0, 3.0])
    x = P.conto_anno(Ea, w, 2.0, 2.0, c, spy, gc, False)
    assert np.allclose(x, [0.0001 + 0.02 - P.DEBITO - 0.0005 * 2, 0.0001 - 3 * P.DEBITO])
    assert np.allclose(P.conto_anno(Ea, w, 0.5, 0.0, c, spy, gc, False), [0.0051, 0.0001])
    assert np.allclose(P.conto_anno(Ea, w, 1.0, 0.0, c, spy, gc, True), [0.03 - P.DEBITO, -3 * P.DEBITO])
