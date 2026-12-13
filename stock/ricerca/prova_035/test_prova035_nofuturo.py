"""Prova 35: nessun segnale usa la barra di t+1; l'ordine va all'apertura di t+1, mai alla chiusura di t."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_035 import prova as p


def _barre(n=400, seme=1):
    rng = np.random.default_rng(seme)
    c = 100 * np.cumprod(1 + rng.normal(0, 0.01, n))
    o = c * (1 + rng.normal(0, 0.003, n))
    h = np.maximum(o, c) * (1 + np.abs(rng.normal(0, 0.003, n)))
    l = np.minimum(o, c) * (1 - np.abs(rng.normal(0, 0.003, n)))
    idx = pd.bdate_range("2000-01-03", periods=n)
    return pd.DataFrame({"Open": o, "High": h, "Low": l, "Close": c, "AdjOpen": o, "AdjClose": c}, index=idx)


def test_indicatori_non_guardano_avanti():
    d = _barre()
    taglio = 250
    a, b = d, d.iloc[:taglio + 1]
    assert np.allclose(p.ibs(a.High.values, a.Low.values, a.Close.values)[:taglio + 1], p.ibs(b.High.values, b.Low.values, b.Close.values), equal_nan=True)
    assert np.allclose(p.rsi2(a.AdjClose.values)[:taglio + 1], p.rsi2(b.AdjClose.values), equal_nan=True)
    assert np.allclose(p.media(a.AdjClose.values, 200)[:taglio + 1], p.media(b.AdjClose.values, 200), equal_nan=True)
    # cambiare le barre dopo t non cambia gli indicatori fino a t
    c = d.copy()
    c.iloc[taglio + 1:, :] = c.iloc[taglio + 1:, :] * 3
    assert np.allclose(p.rsi2(c.AdjClose.values)[:taglio + 1], p.rsi2(a.AdjClose.values)[:taglio + 1], equal_nan=True)


def test_rsi_estremi():
    su = 100 + np.arange(30.0)
    assert p.rsi2(su)[-1] == 100.0
    giu = 100 - np.arange(30.0) * 0.5
    assert p.rsi2(giu)[-1] == 0.0


def test_entrata_all_apertura_di_t_piu_1():
    n = 30
    idx = pd.bdate_range("2000-01-03", periods=n)
    o = np.full(n, 100.0); c = np.full(n, 100.0); h = np.full(n, 101.0); l = np.full(n, 99.0)
    c[5] = 99.1                       # IBS(5) = 0,05: segnale alla chiusura del giorno 5
    o[6], c[6] = 99.5, 100.5          # il giorno 6 si compra all'apertura e si vende alla chiusura
    d = pd.DataFrame({"Open": o, "High": h, "Low": l, "Close": c, "AdjOpen": o, "AdjClose": c}, index=idx)
    r = p.simula_ibs(d, 0.10, 1)
    x = r["netta"]
    assert len(r["operazioni"]) == 1 and r["operazioni"][0]["entrata"] == 6
    assert abs(x.iloc[5]) < 1e-15                                            # il giorno del segnale non guadagna nulla
    assert abs(x.iloc[6] - (100.5 / 99.5 - 1 - 0.0004)) < 1e-12              # apertura -> chiusura del giorno dopo, costi 0,02% per lato
    assert (x.drop(x.index[6]).abs() < 1e-15).all()


def test_nessuna_nuova_entrata_in_posizione():
    n = 30
    idx = pd.bdate_range("2000-01-03", periods=n)
    o = np.full(n, 100.0); c = np.full(n, 100.0); h = np.full(n, 101.0); l = np.full(n, 99.0)
    c[5] = 99.1; c[6] = 99.1          # due segnali di fila
    d = pd.DataFrame({"Open": o, "High": h, "Low": l, "Close": c, "AdjOpen": o, "AdjClose": c}, index=idx)
    r = p.simula_ibs(d, 0.10, 2)
    assert [(o_["entrata"], o_["uscita"]) for o_ in r["operazioni"]] == [(6, 7)]
