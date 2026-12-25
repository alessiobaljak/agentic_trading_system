"""Test sui punti dove si puo' guardare nel futuro. python3 -m pytest stock/ricerca/prova_186/test_prova186.py -q"""
import numpy as np
import pandas as pd
from stock.ricerca.prova_186 import prova as P


def _versioni(g, a, b, extra=999.0):
    m = g.to_period("M")
    righe = [(str(g.date()), str((g - pd.Timedelta(days=1)).date()), f"{(m - k).start_time:%Y-%m-%d}", v) for k, v in ((3, b), (2, a), (1, extra))]
    return pd.DataFrame(righe, columns=["decisione", "versione", "mese", "cpi"])


def test_segnale_solo_con_dati_di_prima():
    g = pd.DatetimeIndex([pd.Timestamp("2020-03-02")])
    t5 = pd.Series([1.5, 9.0, 9.0], index=pd.to_datetime(["2020-02-28", "2020-03-02", "2020-03-03"]))
    s = P.segnali(g, _versioni(g[0], 101.0, 100.0), t5)
    assert np.isclose(s.s.iloc[0], 12.0 - 1.5) and s.t5_data.iloc[0] < g[0]
    s2 = P.segnali(g, _versioni(g[0], 101.0, 100.0, extra=1.0), t5)      # il mese m-1 non entra
    assert s2.s.iloc[0] == s.s.iloc[0]


def test_posizione_dal_giorno_dopo():
    cal = pd.bdate_range("2021-01-04", periods=60)
    rng = np.random.default_rng(0)
    R = pd.DataFrame(rng.normal(0, 0.01, (60, 3)), index=cal, columns=["VTIP", "VGSH", "SPY"])
    d = pd.DatetimeIndex([cal[0], cal[20], cal[40]])
    a = P.conto(R, pd.Series([1, -1, 1], index=d)).x
    b = P.conto(R, pd.Series([1, 1, 1], index=d)).x                      # cambia il segnale della seconda decisione
    pd.testing.assert_series_equal(a.loc[:cal[20]], b.loc[:cal[20]])
    R2 = R.copy(); R2.iloc[31:] = 0.02
    pd.testing.assert_series_equal(a.loc[:cal[30]], P.conto(R2, pd.Series([1, -1, 1], index=d)).x.loc[:cal[30]])
    assert a.index[0] == cal[1]
