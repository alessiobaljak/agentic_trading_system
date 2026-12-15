"""L'esame al netto degli interessi (decisione del proprietario del 15 dicembre 2026)."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_001 import esame as e
from stock.ricerca import contanti as c


def test_solo_contanti_non_passa_piu():
    giorni = pd.bdate_range("2016-01-04", "2024-12-31")
    rng = np.random.default_rng(1)
    cassa = pd.Series(0.03 / 252, index=giorni)
    # strategia quasi tutta in contanti: interessi più un rumore minuscolo senza guadagno
    x = cassa + rng.normal(0, 0.0002, len(giorni))
    prima = e.esame(x)
    dopo = e.esame(x, contanti=cassa)
    assert prima["misure"]["sharpe"] > 5            # gli interessi gonfiano lo Sharpe
    assert abs(dopo["misure"]["sharpe"]) < 1        # oltre i contanti non resta niente
    assert dopo["esame"]["oltre_i_contanti"] is True and not dopo["esame"]["passa_esame_e_confronto"]


def test_contanti_usa_il_tasso_del_giorno_prima():
    idx = pd.DatetimeIndex(["2024-12-30", "2024-12-31"])
    s = c.contanti_giornalieri(idx)
    t = c._leggi()
    assert abs(s.loc["2024-12-31"] - t.loc["2024-12-30"] / 100 / 252) < 1e-12
