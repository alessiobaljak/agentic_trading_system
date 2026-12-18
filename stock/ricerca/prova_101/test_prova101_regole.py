"""Test della prova 101: segnale solo con dati fino al ritardo scritto; posizione all'apertura dopo; seme 7; niente dal 2025."""
import numpy as np
import pandas as pd
import pytest

from stock.ricerca import vault
from stock.ricerca.prova_101 import prova as P


def _dati(n=400, seed=2):
    d = pd.bdate_range("2019-01-01", periods=n)
    g = np.random.default_rng(seed)
    return {"DFII10": pd.Series(g.normal(0, 1, n).cumsum(), index=d), "DTWEXBGS": pd.Series(g.normal(0, 1, n).cumsum(), index=d)}, d


def test_il_tasso_reale_usa_solo_fino_al_giorno_prima():
    D, d = _dati()
    i0 = 300
    a = P.in_calo(D, d, i0, 63, ("tasso",))
    v0 = P.variazione(D["DFII10"], d[i0 - 1], 63)
    D2 = {k: s.copy() for k, s in D.items()}
    D2["DFII10"].iloc[i0:] += 1000.0                         # il valore del giorno del segnale e il futuro non contano
    assert P.in_calo(D2, d, i0, 63, ("tasso",)) == a
    assert P.variazione(D2["DFII10"], d[i0 - 1], 63) == v0
    D3 = {k: s.copy() for k, s in D.items()}
    D3["DFII10"].iloc[i0 - 1] += 1000.0                      # il giorno prima conta
    assert P.variazione(D3["DFII10"], d[i0 - 1], 63) != v0


def test_il_dollaro_ha_ritardo_di_7_giorni():
    D, d = _dati()
    i0 = 300
    lim = d[i0] - pd.Timedelta(days=7)
    D2 = {k: s.copy() for k, s in D.items()}
    D2["DTWEXBGS"][D2["DTWEXBGS"].index > lim] += 1000.0     # tutto cio' che e' dopo il ritardo cambia: il segnale no
    assert P.in_calo(D2, d, i0, 63, ("dollaro",)) == P.in_calo(D, d, i0, 63, ("dollaro",))
    D3 = {k: s.copy() for k, s in D.items()}
    D3["DTWEXBGS"][D3["DTWEXBGS"].index <= lim] += np.arange((D3["DTWEXBGS"].index <= lim).sum()) * 10.0
    assert P.variazione(D3["DTWEXBGS"], lim, 63) != P.variazione(D["DTWEXBGS"], lim, 63)


def test_sceso_e_strettamente_negativo():
    d = pd.bdate_range("2019-01-01", periods=100)
    piatta = pd.Series(1.0, index=d)
    assert not P.in_calo({"DFII10": piatta, "DTWEXBGS": piatta}, d, 99, 63, ("tasso",))
    giu = pd.Series(np.linspace(2, 1, 100), index=d)
    assert P.in_calo({"DFII10": giu, "DTWEXBGS": giu}, d, 99, 63, ("tasso", "dollaro"))
    assert not P.in_calo({"DFII10": giu, "DTWEXBGS": piatta}, d, 99, 63, ("tasso", "dollaro"))


def test_la_posizione_entra_all_apertura_dopo():
    pos = P.posizioni(10, {3: True})
    assert pos[3] == 0.0 and pos[4] == 1.0                   # segnale a riga 3: dentro dall'apertura di riga 4
    rn = np.zeros(10); ri = np.zeros(10); rn[4] = 0.05; ri[4] = 0.1
    x, _, o = P.serie_conto(pos, rn, ri, np.zeros(10), 0.0)
    assert x[4] == pytest.approx(0.1 - (P.COMM + P.SCARTO)) and o[4]   # notte fuori, giorno dentro, costo di acquisto all'apertura


def test_seme_e_periodo():
    assert P.SEME == 7 and P.N_CASO == 1000 and P.SPOSTA_MIN == 126
    D = P.carica()
    for k, s in D.items():
        assert s.index.max() <= vault.FINE_SVILUPPO, k
