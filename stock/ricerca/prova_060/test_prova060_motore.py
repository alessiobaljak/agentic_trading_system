"""Prova 60: sigma senza i giorni dopo la decisione; ordine all'apertura del giorno dopo; banda 0,10; prestito solo sopra 1; quota in 0,25-tetto."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_060 import prova as p


def _spy(n=600, seed=1, inizio="2015-01-05"):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range(inizio, periods=n)
    r = rng.normal(0.0004, 0.01, n)
    close = 100 * np.cumprod(1 + r)
    op = close * (1 + rng.normal(0, 0.002, n))
    return pd.DataFrame({"AdjClose": close, "AdjOpen": op, "Close": close, "Open": op}, index=idx)


def _tassi(idx, dff=2.0, dtb=1.0):
    return pd.Series(dff, index=idx), pd.Series(dtb, index=idx)


def test_sigma_non_vede_i_giorni_dopo():
    d = _spy()
    ret = d["AdjClose"].pct_change()
    for par in (p.VARIANTI[1], p.VARIANTI[3], p.VARIANTI[4]):
        a = p.sigma(ret, par)
        r2 = ret.copy(); r2.iloc[301:] = 0.5
        b = p.sigma(r2, par)
        assert np.allclose(a.iloc[:301].dropna(), b.iloc[:301].dropna())
        r3 = ret.copy(); r3.iloc[300] = 0.5
        assert not np.isclose(a.iloc[300], p.sigma(r3, par).iloc[300])    # il giorno di decisione conta


def test_ordine_all_apertura_del_giorno_dopo():
    d = _spy()
    dec = p.decisioni(d.index)
    q = p.quote(p.sigma(d["AdjClose"].pct_change(), p.VARIANTI[1]), p.VARIANTI[1], dec)
    for pos in q:
        assert (pos - 2) in dec               # decisione in i, ordine all'apertura di i+1, quota che rende dall'apertura i+1 all'apertura i+2 (indicata a i+2)
    df = p.conto(p.VARIANTI[1], d, *_tassi(d.index))
    # la quota del primo giorno della serie non e' mai la stessa decisione del suo stesso giorno: costo di apertura solo dove cambia
    assert (df["costo_scambio"][df["dE"] == 0] == 0).all()


def test_banda_e_limiti():
    d = _spy(1200, 5)
    for v, par in p.VARIANTI.items():
        sig = p.sigma(d["AdjClose"].pct_change(), par)
        q = p.quote(sig, par, p.decisioni(d.index), minimo_rend=63)
        vals = list(q.values())
        assert all(p.MINIMO - 1e-12 <= x <= par["tetto"] + 1e-12 for x in vals)
        for a, b in zip(vals[:-1], vals[1:]):
            assert b == a or abs(b - a) >= p.BANDA - 1e-9


def test_prestito_solo_sopra_1():
    d = _spy(1200, 7)
    par = {**p.VARIANTI[5]}
    df = p.conto({**par, "tetto": 2.0}, d, *_tassi(d.index))
    sotto = df[df["E"] <= 1]
    assert (sotto["prestito"] == 0).all()
    sopra = df[df["E"] > 1]
    if len(sopra):
        atteso = (sopra["E"] - 1) * (0.02 + p.SPREAD_PRESTITO) * sopra["giorno_cal"] / 365
        assert np.allclose(sopra["prestito"], atteso)
    assert (df[df["E"] >= 1]["interesse"] == 0).all()
    pr = p.conto(p.VARIANTI[2], d, *_tassi(d.index))
    assert (pr["prestito"] == 0).all()                      # tetto 1: niente prestito mai
