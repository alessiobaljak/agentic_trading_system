"""Test sui punti dove si puo' guardare nel futuro. python3 -m pytest stock/ricerca/prova_185/test_prova185.py -q"""
import numpy as np
import pandas as pd
from stock.ricerca.prova_185 import segnale as S, prova as P


def _finto(n=200):
    cal = pd.bdate_range("2021-01-04", periods=n)
    U = {m: ["A", "B"] for m in cal.to_period("M").unique()}
    rng = np.random.default_rng(1)
    px = pd.DataFrame(rng.uniform(10, 20, (n, 2)), index=cal, columns=["A", "B"])
    pag = pd.DataFrame([(s, cal[i - 10], cal[i], cal[i], float(rng.uniform(0.1, 1)), 100.0, 0.01)
                        for i in range(10, n) for s in "AB" if rng.random() < 0.5],
                       columns=["sim", "ex", "paga", "g", "importo", "azioni", "resa"])
    return cal, U, px, pag


def _D(cal, U, px, pag, monkeypatch):
    monkeypatch.setattr(S, "azioni", lambda cik_m, fra, s, g, uso: 100.0)
    return S.serie_D(pag, cal, U, px, {}, {}).D


def test_D_e_soglia_non_usano_il_futuro(monkeypatch):
    cal, U, px, pag = _finto()
    D = _D(cal, U, px, pag, monkeypatch)
    k = 150
    px2 = px.copy(); px2.iloc[k - 1:] *= 3                    # prezzi da g-1 in poi: D(g) usa g-2
    pag2 = pd.concat([pag[pag.g <= cal[k]], pag[pag.g > cal[k]].assign(importo=99.0)])
    D2 = _D(cal, U, px2, pag2, monkeypatch)
    pd.testing.assert_series_equal(D.loc[:cal[k]], D2.loc[:cal[k]])
    pd.testing.assert_series_equal(S.sopra_soglia(D).loc[:cal[k]], S.sopra_soglia(D2).loc[:cal[k]])
    D3 = D.copy(); D3.iloc[100] = 1.0                          # il D di oggi non entra nella soglia di oggi
    g = D.index[100]
    assert S.sopra_soglia(D3).loc[g]


def test_stacco_non_noto_escluso(monkeypatch):
    cal, U, px, pag = _finto()
    g = cal[120]
    solo = pd.DataFrame([("A", g, g, g, 5.0, 100.0, 0.01)], columns=pag.columns)
    assert _D(cal, U, px, solo, monkeypatch).loc[g] == 0.0


def test_azioni_solo_depositate_prima(monkeypatch):
    righe = ((pd.Timestamp("2021-02-01"), pd.Timestamp("2021-01-20"), 100.0), (pd.Timestamp("2021-05-01"), pd.Timestamp("2021-04-20"), 200.0))
    monkeypatch.setattr(S, "depositi", lambda c, f=(): righe)
    m = {"A": {"2021": 1}}
    g = pd.Timestamp("2021-05-01")
    assert S.azioni(m, {}, "A", g, g) == 100.0
    assert S.azioni(m, {"A": {pd.Timestamp("2021-03-01"): 4.0}}, "A", g, g) == 400.0


def test_conto_non_usa_il_futuro():
    cal = pd.bdate_range("2021-01-04", periods=60)
    r = pd.Series(np.random.default_rng(0).normal(0, 0.01, 60), index=cal)
    w = pd.Series(np.where(np.arange(59) % 7 < 2, 1.8, 0.8), index=cal[1:])
    c = pd.Series(0.0001, index=cal[1:])
    a = P.conto(r, w, c).x
    r2 = r.copy(); r2.iloc[40:] = 0.05
    pd.testing.assert_series_equal(a.iloc[:39], P.conto(r2, w, c).x.iloc[:39])
