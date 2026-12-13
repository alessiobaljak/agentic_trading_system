"""Prova 33: nessuno sguardo nel futuro, su dati finti. Lancio: python3 -m pytest stock/ricerca/prova_033/test_prova033_futuro.py -q"""
import numpy as np
import pandas as pd

from stock.ricerca.prova_033 import coppie as cp


def _dati(T=500, N=30, seme=1):
    rng = np.random.default_rng(seme)
    base = np.cumsum(rng.normal(0, 0.01, (T, 4)), 0)
    L = base[:, rng.integers(0, 4, N)] + np.cumsum(rng.normal(0, 0.01, (T, N)), 0)
    return 50 * np.exp(L)


def _costruisci(C, famiglia, t, F=126, P=5, K=1.5):
    ok = np.ones(C.shape[1], bool)
    Cf = pd.DataFrame(C).ffill().to_numpy()
    if famiglia == "A":
        sc = {t: cp.scegli_distanza(C, ok, t, F, P, None)}
    else:
        sc = {t: cp.scegli_residuo(C, ok, t, F, P)}
    S, ops = cp.costruisci_posizioni(C, Cf, ok, [t], F, P, K, famiglia, sc)
    return sc, S, ops


def test_scelta_usa_solo_la_formazione():
    t, F = 200, 126
    C = _dati()
    C2 = C.copy()
    C2[t:] *= np.random.default_rng(5).uniform(0.5, 2.0, C[t:].shape)      # il futuro cambia
    for fam in ("A", "B"):
        assert _costruisci(C, fam, t)[0] == _costruisci(C2, fam, t)[0]


def test_posizione_di_ieri_non_dipende_dal_futuro():
    t, F = 200, 126
    C = _dati()
    for fam in ("A", "B"):
        _, S, ops = _costruisci(C, fam, t, K=1.0)
        assert len(ops) > 0
        for x in (230, 260, 300):
            C2 = C.copy()
            C2[x + 1:] *= np.random.default_rng(7).uniform(0.5, 2.0, C[x + 1:].shape)
            _, S2, _ = _costruisci(C2, fam, t, K=1.0)
            assert np.allclose(S[:x + 1], S2[:x + 1]), (fam, x)


def test_ordine_alla_chiusura_del_giorno_dopo():
    d = np.zeros(40)
    d[10:20] = 2.0                                # segnale alla chiusura del giorno 10 (sigma 1, K 1,5)
    d[20] = -0.1                                  # incrocio alla chiusura del 20
    ev = cp.eventi_coppia(d, np.ones(40, bool), 5, 39, 1.0, 1.5, 0.0)
    assert ev == [(11, 21, 1, "incrocio")]        # entra alla chiusura del 11, esce alla chiusura del 21


def test_stop_scadenza_e_riapertura():
    d = np.zeros(60)
    d[10:12] = 2.0; d[12] = 3.5; d[13:] = 3.5                      # perdita: esce alla chiusura del 13, poi non si riapre
    ev = cp.eventi_coppia(d, np.ones(60, bool), 5, 59, 1.0, 1.5, 0.0)
    assert ev == [(11, 13, 1, "perdita")]
    d = np.zeros(60)
    d[10:30] = 2.0; d[30] = 0.0                   # incrocio a 30, poi riapre una volta sola
    d[31:35] = 0.0; d[35:40] = -2.0; d[40] = 0.0; d[41:45] = 0.0; d[45:55] = 2.0; d[55:] = 0.0
    ev = cp.eventi_coppia(d, np.ones(60, bool), 5, 59, 1.0, 1.5, 0.0)
    assert [e[3] for e in ev] == ["incrocio", "incrocio"]  # la terza apertura (giorno 45) non c'e'


def test_adf_di_una_serie_stazionaria_e_sotto_il_critico():
    rng = np.random.default_rng(3)
    F = 252
    b = np.cumsum(rng.normal(0, 0.01, F))
    a = b + rng.normal(0, 0.01, F)                # cointegrate
    c = np.cumsum(rng.normal(0, 0.01, F))         # camminata a caso indipendente
    L = np.column_stack([a, b, c])
    st = cp.adf_residui(L, 0)
    assert st[1] < cp.CRITICO_EG and st[2] > st[1]
