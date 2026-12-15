"""Test della prova 65: beta senza il futuro, ordine all'apertura del giorno dopo, pari beta, banda 0,05, prestito solo sul corto."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_065 import prova as P


def _prezzi(n=400, seed=1):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2020-01-01", periods=n)
    spy = pd.Series(rng.normal(0.0003, 0.01, n), index=idx)
    f = pd.DataFrame({"A": 0.6 * spy + rng.normal(0, 0.004, n), "B": 1.4 * spy + rng.normal(0, 0.004, n)}, index=idx)
    return idx, spy, f


def test_beta_senza_il_futuro():
    idx, spy, f = _prezzi()
    b1 = P.beta_serie(f, spy)
    t = idx[300]
    f2, spy2 = f.copy(), spy.copy()
    f2.iloc[301:] = 0.5
    spy2.iloc[301:] = -0.5                      # tutto dopo t cambiato
    b2 = P.beta_serie(f2, spy2)
    assert np.allclose(b1.loc[t].values, b2.loc[t].values)
    assert 0.3 <= b1.loc[t].min() and b1.loc[t].max() <= 2.0
    assert abs(b1.loc[t, "A"] - 0.6) < 0.15 and abs(b1.loc[t, "B"] - 1.4) < 0.15


def _strum(idx, cl):
    s = {}
    for k, c in enumerate(cl):
        close = pd.Series(100.0 * (1.001 + 0.0 * k) ** np.arange(len(idx)), index=idx)
        s[c] = pd.DataFrame({"AdjClose": close, "AdjOpen": close.shift(1).fillna(close.iloc[0]) * 1.002})
    return s


def test_ordine_all_apertura_del_giorno_dopo():
    idx = pd.bdate_range("2021-01-01", periods=10)
    strum = _strum(idx, ["SPLV"])
    ordine = pd.DataFrame({"SPLV": [1.0]}, index=[idx[3]])
    flat = pd.Series(0.0, index=pd.date_range("2020-12-01", "2021-02-01"))
    df, contr, p_new = P.simula(strum, ordine, idx, flat, flat)
    assert p_new["SPLV"].iloc[3] == 0.0 and p_new["SPLV"].iloc[4] == 1.0          # nel giorno t nessuna posizione, dal giorno dopo si
    assert contr["SPLV"].iloc[3] == 0.0 and contr["SPLV"].iloc[4] != 0.0           # il giorno dopo guadagna solo apertura -> chiusura
    o, c = strum["SPLV"]["AdjOpen"].iloc[4], strum["SPLV"]["AdjClose"].iloc[4]
    assert abs(contr["SPLV"].iloc[4] - (c / o - 1)) < 1e-12
    assert abs(df["c_scambi"].iloc[4] - P.COSTO_FONDO) < 1e-12 and df["c_scambi"].iloc[3] == 0.0


def test_pari_beta_gamba_a():
    idx, spy, f = _prezzi()
    adj = pd.DataFrame({"SPLV": (1 + f["A"]).cumprod(), "SPHB": (1 + f["B"]).cumprod(), "SPY": (1 + spy).cumprod()})
    for c in ("USMV", "MTUM", "QUAL", "VLUE"):
        adj[c] = adj["SPLV"]
    ret = adj.pct_change()
    beta = P.beta_serie(ret[P.FONDI], ret["SPY"])
    me = P.fine_mese(idx)
    b = P.bersagli(P.VARIANTI[1], adj, beta, me)
    assert len(b) > 0
    for t, w in b.iterrows():
        assert w["SPLV"] == 1.0 and w["SPHB"] < 0
        assert abs(w["SPLV"] * beta.loc[t, "SPLV"] + w["SPHB"] * beta.loc[t, "SPHB"]) < 1e-9     # esposizione al mercato nulla
    b2 = P.bersagli(P.VARIANTI[2], adj, beta, me)
    assert (b2["SPHB"] == -1.0).all()
    b3 = P.bersagli(P.VARIANTI[3], adj, beta, me)                                # gamba B: copertura con lo SPY, beta zero
    for t, w in b3.iterrows():
        assert abs(sum(w[c] * beta.loc[t, c] for c in P.FONDI5) + w["SPY"]) < 1e-9


def test_banda_005():
    t = pd.bdate_range("2021-01-29", periods=3)
    bers = pd.DataFrame({"SPLV": [1.0, 1.0, 1.0], "SPHB": [-0.50, -0.54, -0.60]}, index=t)
    od = P.ordini(bers)
    assert od["SPHB"].tolist() == [-0.50, -0.50, -0.60]       # 0,04 resta, 0,10 cambia
    assert od["SPLV"].tolist() == [1.0, 1.0, 1.0]
    sotto = P.ordini(pd.DataFrame({"SPLV": [1.0, 1.049], "SPHB": [-0.5, -0.5]}, index=t[:2]))
    assert sotto["SPLV"].tolist() == [1.0, 1.0]


def test_prestito_solo_sul_corto():
    idx = pd.bdate_range("2021-01-01", periods=12)
    strum = _strum(idx, ["SPLV", "SPHB"])
    zero = pd.Series(0.0, index=pd.date_range("2020-12-01", "2021-02-01"))
    solo_lungo = pd.DataFrame({"SPLV": [1.0], "SPHB": [0.0]}, index=[idx[1]])
    df, _, _ = P.simula(strum, solo_lungo, idx, zero, zero)
    assert df["c_prestito"].abs().sum() == 0.0
    con_corto = pd.DataFrame({"SPLV": [1.0], "SPHB": [-0.5]}, index=[idx[1]])
    df2, _, _ = P.simula(strum, con_corto, idx, zero, zero)
    giorni = pd.Series(idx, index=idx).diff().dt.days.fillna(1)
    atteso = (0.5 * P.PRESTITO * giorni / 365).iloc[3:].sum()                    # posizione tenuta dalla chiusura del giorno 2
    assert abs(df2["c_prestito"].iloc[3:].sum() - atteso) < 1e-12
    assert df2["c_prestito"].iloc[:3].sum() == 0.0
