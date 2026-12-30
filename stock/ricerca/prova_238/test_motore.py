"""I segnali delle prove 238-242 non guardano avanti, e il motore esegue all'apertura dopo."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_238 import motore as M
from stock.ricerca.prova_238.prova import segnale as bollinger
from stock.ricerca.prova_239.prova import segnale as doppio7
from stock.ricerca.prova_240.prova import segnale as soglie
from stock.ricerca.prova_242.prova import segnale as medie

SEGNALI = [bollinger, doppio7, lambda c: soglie(c, 0.20, 0.05), lambda c: soglie(c, 0.10, 0.05), lambda c: medie(c, 50, 200)]


def test_segnali_non_guardano_avanti():
    d = M.dati("SPY")
    rng = np.random.default_rng(1)
    for taglio in (2000, 5900, 6500, 7500):
        c2 = d["Close"].copy()
        c2.iloc[taglio:] *= rng.uniform(0.5, 1.5, len(c2) - taglio)
        for f in SEGNALI:
            pd.testing.assert_series_equal(f(d["Close"]).iloc[:taglio], f(c2).iloc[:taglio])
            pd.testing.assert_series_equal(M.voluta_da(f(d["Close"])).iloc[:taglio + 1], M.voluta_da(f(c2)).iloc[:taglio + 1])


def test_ordine_all_apertura_dopo_e_spese():
    idx = pd.bdate_range("2020-01-01", periods=4)
    d = pd.DataFrame({"AO": [100, 100, 110, 120.0], "Adj Close": [100, 105, 115, 120.0]}, index=idx)
    d["Open"], d["Close"] = d["AO"], d["Adj Close"]
    x, forzate = M.simula(d.iloc[1:], np.array([1.0, 1.0, 0.0]), 0.0, d.iloc[0], np.zeros(3))
    assert forzate == 0 and abs(x.iloc[0] - (1.05 / 1.0002 - 1)) < 1e-4
    assert abs(np.prod(1 + x) - 1.2 * (1 - 0.0004)) < 2e-4


def test_leva_paga_il_debito():
    idx = pd.DatetimeIndex(["2020-01-02", "2020-01-03", "2020-01-06"])
    d = pd.DataFrame({k: 100.0 for k in ("AO", "Adj Close", "Open", "Close")}, index=idx)
    x, _ = M.simula(d.iloc[1:], np.array([2.0, 2.0]), 2.0, d.iloc[0], np.zeros(2))
    assert abs(x.iloc[1] + 0.0675 * 3 / 360) < 2e-4
