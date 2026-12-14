import math
import numpy as np
from stock.ricerca.prova_018 import conto
from stock.ricerca.prova_046 import p46_esame as pe
from stock.ricerca import vault
import pandas as pd


def test_sconto_uguale_a_conto_con_ingressi_riscalati():
    rng = np.random.default_rng(0)
    sr = list(rng.normal(0.3, 0.4, 300))
    k = math.sqrt(252 / 12)       # Sharpe mensile -> "annuo" di conto.py (252) senza cambiare i valori per periodo
    atteso = conto.sharpe_corretto(0.9 * k, 100, -0.2, 4.0, [x * k for x in sr], 636)
    mio = pe.prob(0.9, 100, -0.2, 4.0, pe.sr0(sr, 636))
    assert abs(atteso - mio) < 1e-9


def test_sharpe_mensile():
    x = pd.Series([0.01, -0.01, 0.02, 0.0, 0.01])
    assert abs(pe.sharpe(x) - x.mean() / x.std(ddof=1) * math.sqrt(12)) < 1e-12


def test_taglia_toglie_il_2025():
    d = pd.DataFrame({"ret": [1, 2]}, index=pd.to_datetime(["2024-12-31", "2025-01-31"]))
    assert len(vault.taglia(d)) == 1
