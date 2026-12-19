"""Test della prova 113: percentile senza il giorno t, ordine all'apertura di t+2, riempimento al massimo 3 giorni, niente dal 2025, seme 113, quote della V6 fra 0 e 1."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_113 import prova as P


def _x(n=1300, seed=1):
    return pd.Series(np.random.default_rng(seed).normal(size=n).cumsum(), index=pd.bdate_range("2010-01-04", periods=n))


def test_il_percentile_non_usa_il_giorno_t():
    x = _x()
    a = P.soglia(x)
    y = x.copy()
    y.iloc[1200] = 1e6
    b = P.soglia(y)
    assert a.iloc[1200] == b.iloc[1200] and a.iloc[1201] != b.iloc[1201]


def test_ordine_all_apertura_di_t_piu_2():
    s = pd.Series(False, index=pd.bdate_range("2020-01-01", periods=10))
    s.iloc[4] = True
    w = P.pesi(s)
    assert w.iloc[5] == 1.0 and w.iloc[6] == 0.0 and w.iloc[7] == 1.0     # stato del giorno 4 -> posizione dal giorno 6
    assert P.pesi(s, 1).iloc[5] == 0.0


def test_nessun_riempimento_oltre_3_giorni():
    cal = pd.bdate_range("2020-01-01", periods=12)
    x = pd.Series([1.0], index=[cal[0]])
    f = P.riempi(x, cal)
    assert f.iloc[:4].notna().all() and f.iloc[4:].isna().all()


def test_nessun_dato_dal_2025():
    assert P.carica_spy().index.max() <= pd.Timestamp("2024-12-31")
    assert all(v.index.max() <= pd.Timestamp("2024-12-31") for v in P.carica_indici().values())


def test_seme_113():
    assert P.SEME == 113 and P.RITARDO == 2 and P.N_CASO == 1000 and P.SPOSTA_MIN == 63


def test_v6_quote_fra_0_e_1():
    spy = P.carica_spy()
    q = P.stati(spy, P.carica_indici())["V6_quota"].dropna()
    assert q.min() >= 0 and q.max() <= 1 and set(np.round(q.unique() * 3).astype(int)) <= {0, 1, 2, 3}
