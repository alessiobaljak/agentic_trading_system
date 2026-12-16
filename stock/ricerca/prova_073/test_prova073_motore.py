"""Test della prova 73: finestra senza il giorno dopo, ordine all'apertura del giorno dopo, SPY = 1 - lunghi, tetti 1,0 / 0,6 / 0,5,
il corto paga prestito titoli e nessun interesse, il segno usa il rendimento oltre i contanti, lo SPY viene scambiato e costa."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_073 import prova as P

IDX = pd.bdate_range("2015-01-01", periods=800)
CL = ["TLT", "GLD", "DBC", "UUP"]
V1 = {**P.VARIANTI[1], "fondi": CL}


def prezzi(seed=1, drift=0.0004):
    rng = np.random.default_rng(seed)
    return pd.DataFrame({c: 100 * np.cumprod(1 + drift + 0.01 * rng.standard_normal(len(IDX))) for c in CL}, index=IDX)


def fondi_da(adj):
    return {c: pd.DataFrame({"AdjClose": adj[c], "AdjOpen": adj[c].shift(1).bfill()}) for c in CL}


def spy_da(rend=0.0):
    a = pd.Series(100 * np.cumprod(1 + rend + 0 * np.arange(len(IDX))), index=IDX)
    return pd.DataFrame({"AdjClose": a, "AdjOpen": a.shift(1).bfill()})


def cash(tasso=0.0):
    return (1 + pd.Series(tasso, index=IDX)).cumprod()


DFF = pd.Series(0.0, index=pd.date_range("2014-01-01", "2018-12-31"))


def test_finestra_senza_il_giorno_dopo():
    adj = prezzi()
    t = P.fine_mese(IDX)
    b1 = P.bersagli(P.quote_grezze(adj, cash(), V1), t)
    adj2 = adj.copy()
    cut = t[len(t) // 2]
    adj2.loc[adj2.index > cut] *= 3.0
    b2 = P.bersagli(P.quote_grezze(adj2, cash(), V1), t)
    comuni = b1.index[b1.index <= cut]
    assert len(comuni) > 0 and np.allclose(b1.loc[comuni], b2.loc[comuni])


def test_ordine_all_apertura_del_giorno_dopo():
    adj = prezzi()
    t = P.fine_mese(IDX)
    od = P.ordini(P.bersagli(P.quote_grezze(adj, cash(), V1), t))
    od.iloc[3] = [0.10, 0.0, 0.0, 0.0]; od.iloc[2] = 0.0
    tm = od.index[3]
    df, contr, pos = P.simula(fondi_da(adj), spy_da(), od, IDX, DFF)
    i = IDX.get_loc(tm)
    assert (pos.iloc[i] == od.iloc[2]).all()
    assert (pos.iloc[i + 1] == od.loc[tm]).all()
    assert np.isclose(df["rotazione"].iloc[i], 0.0)
    assert np.isclose(df["rotazione"].iloc[i + 1], 0.10)


def test_lunghi_pagati_con_lo_spy():
    """Con SPY fermo e un solo fondo lungo che sale del 10% in un giorno, la gamba e' q * (10% - rendimento SPY): SPY = 1 - lunghi."""
    adj = pd.DataFrame(100.0, index=IDX, columns=CL)
    adj.iloc[300:, 0] = 110.0                                   # TLT +10% di giorno
    od = pd.DataFrame(0.0, index=[IDX[100]], columns=CL); od.iloc[0, 0] = 0.4
    fondi = {c: pd.DataFrame({"AdjClose": adj[c], "AdjOpen": adj[c].shift(1).bfill()}) for c in CL}
    fondi["TLT"].loc[IDX[300], "AdjOpen"] = 100.0
    spy = spy_da()
    df, contr, pos = P.simula(fondi, spy, od, IDX, DFF)
    assert np.isclose(df["lunghi"].iloc[200], 0.4)             # quota SPY = 1 - 0.4 = 0.6
    assert np.isclose(df["lordo"].iloc[300], 0.4 * 0.10)
    d3, _, _ = P.simula(fondi, spy, od, IDX, DFF, finanz="prestito")
    assert np.isclose(d3["rotazione_spy"].sum(), 0.0)         # con il prestito lo SPY non si tocca


def test_tetti():
    q = pd.Series({"a": 0.15, "b": 0.15, "c": 0.15, "d": 0.15, "e": 0.15, "f": -0.15, "g": -0.15, "h": -0.15, "i": -0.15})
    p = P.limita(q)
    assert p.abs().sum() <= 1.0 + 1e-12
    assert p.clip(lower=0).sum() <= 0.60 + 1e-12
    assert (-p).clip(lower=0).sum() <= 0.50 + 1e-12
    solo_lunghi = pd.Series({f"f{i}": 0.15 for i in range(10)})
    assert np.isclose(P.limita(solo_lunghi).sum(), 0.60)
    solo_corti = pd.Series({f"f{i}": -0.15 for i in range(10)})
    assert np.isclose(P.limita(solo_corti).abs().sum(), 0.50)


def test_il_corto_paga_prestito_titoli_e_nessun_interesse():
    adj = pd.DataFrame(100.0, index=IDX, columns=CL)           # prezzi fermi: nessun rendimento
    od = pd.DataFrame(0.0, index=[IDX[100]], columns=CL); od.iloc[0, 1] = -0.30
    fondi = fondi_da(adj)
    df, _, _ = P.simula(fondi, spy_da(), od, IDX, pd.Series(0.05, index=DFF.index))   # DFF 5%: non deve contare
    g = df.iloc[200]
    assert np.isclose(g["c_corto"], 0.30 * 0.005 * 1 / 365)
    assert g["c_lungo"] == 0 and g["lordo"] == 0
    assert np.isclose(df["c_corto"].iloc[101:].sum(), 0.30 * 0.005 * (IDX[-1] - IDX[101]).days / 365, rtol=1e-6)


def test_il_segno_usa_il_rendimento_oltre_i_contanti():
    adj = pd.DataFrame({c: 100.0 * (1.0002) ** np.arange(len(IDX)) for c in CL}, index=IDX)   # +0,02% al giorno
    q_zero = P.quote_grezze(adj, cash(0.0), {**V1, "L": [126]})
    q_alta = P.quote_grezze(adj, cash(0.0005), {**V1, "L": [126]})     # contanti +0,05% al giorno: piu' dei fondi
    t = IDX[-1]
    assert (q_zero.loc[t] > 0).all() and (q_alta.loc[t] < 0).all()


def test_lo_spy_viene_scambiato_e_costa():
    adj = pd.DataFrame(100.0, index=IDX, columns=CL)
    od = pd.DataFrame(0.0, index=[IDX[100]], columns=CL); od.iloc[0, 0] = 0.3   # TLT, scarto 0,02%
    df, _, _ = P.simula(fondi_da(adj), spy_da(), od, IDX, DFF)
    giorno = df.iloc[101]
    assert np.isclose(giorno["rotazione_spy"], 0.3)
    atteso = 0.3 * (0.0005 + 0.0002) + 0.3 * (0.0005 + 0.0002)           # fondo comprato + SPY venduto
    assert np.isclose(giorno["c_scambi"], atteso)
    assert np.isclose(giorno["c_sec"], P.SEC * 0.3)                      # SEC solo sulla vendita dello SPY
