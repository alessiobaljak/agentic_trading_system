"""Controlli del motore della prova 34: nessuno sguardo nel futuro, ritardo di due giorni, costi."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_034 import prova as p


def _idx(n):
    return pd.bdate_range("2020-01-01", periods=n)


def test_posizione_ritardata_di_due_giorni():
    s = pd.Series([True, False, False, True, False, False], index=_idx(6))
    pos = p.posizione({"famiglia": "A", "lato": "lungo_o_fuori"}, s)
    assert np.isnan(pos.iloc[0]) and np.isnan(pos.iloc[1])   # i primi due giorni non hanno segnale
    assert pos.iloc[2] == 1.0 and pos.iloc[3] == 0.0 and pos.iloc[5] == 1.0


def test_picco_tenuta_e_riavvio():
    s = pd.Series([True, False, True, False, False, False, False, False], index=_idx(8))
    pos = p.posizione({"famiglia": "C", "T": 3}, s)
    # segnali in 0 e 2 -> posizione sui giorni 2..4 e 4..6
    assert list(pos.values) == [0, 0, 1, 1, 1, 1, 1, 0]


def test_futuro_non_cambia_il_passato():
    rng = np.random.default_rng(0)
    i = _idx(400)
    spy = pd.Series(100 * np.cumprod(1 + rng.normal(0, .01, 400)), index=i)
    vix = pd.Series(rng.uniform(12, 30, 400), index=i)
    d = {"spy": spy, "VIX": vix, "VIX3M": vix * 1.05}
    for v in ({"famiglia": "A", "soglia": .95}, {"famiglia": "B", "R": 10, "regola": "sopra_mediana_252"}, {"famiglia": "C", "X": .1}):
        a = p.segnale(v, d)
        d2 = {k: x.copy() for k, x in d.items()}
        for x in d2.values():
            x.iloc[300:] = x.iloc[300:] * 3
        b = p.segnale(v, d2)
        assert a.iloc[:300].equals(b.iloc[:300])


def test_costi_di_un_giro():
    i = _idx(5)
    pos = pd.Series([0, 1, 1, 0, 0], index=i, dtype=float)
    ret = pd.Series(0.0, index=i)
    x = p.simula(pos, ret, pd.Series(1, index=i))
    assert abs(x.sum() + 2 * p.LATO + p.SEC) < 1e-12
