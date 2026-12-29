"""Test brevi della prova 217, su dati finti: python3 -m pytest stock/ricerca/prova_217 -q"""
import numpy as np
import pandas as pd

from stock.ricerca.prova_217 import motore as M


def finto(n=12, T=600, seme=1):
    g = np.random.default_rng(seme)
    cal = pd.bdate_range("2015-01-01", periods=T)
    return {"cal": cal, "R": g.normal(0.0005, 0.01, (T, n)), "c": np.full(T, 0.0001), "spy": g.normal(0.0004, 0.01, T), "cassa": np.arange(n) % 2 == 0,
            "primo": np.zeros(n, int), "L": np.ones(n)}


def test_decisione_senza_rendimenti_dopo_d_meno_1():
    p = finto()
    D = 400
    for N, pesi in ((252, "uguali"), (63, "uguali"), (252, "inverso_vol")):
        prima = M.decidi(D, p, M.accese(D, N, p["R"], p["c"], p["cassa"], p["primo"]), True, pesi)
        q = {**p, "R": p["R"].copy(), "c": p["c"].copy(), "spy": p["spy"].copy()}
        q["R"][D:], q["c"][D:], q["spy"][D:] = 0.3, 0.2, -0.4
        dopo = M.decidi(D, q, M.accese(D, N, q["R"], q["c"], q["cassa"], q["primo"]), True, pesi)
        assert np.array_equal(prima["on"], dopo["on"]) and np.allclose(prima["q"], dopo["q"])


def test_tetto_di_leva():
    w, L = np.array([0.25, 0.25, 0.25, 0.25]), np.array([2.5, 2.0, 1.5, 1.0])
    m = M.con_tetto(10.0, w, L)
    assert np.isclose((m * w * L).sum(), 1.9)
    p = finto(n=1, T=10)
    p["L"], p["R"] = np.array([1.0]), np.zeros((10, 1))
    p["R"][3, 0] = -0.10                                   # la perdita porta la leva da 1,9 sopra 2
    r = M.simula(p, {2: np.array([1.9])}, 2, spesa=0.0, debito=0.0)
    assert r["leva_chiusura"].iloc[1] > 2.0 and r["tagli"] == 1
    assert np.isclose(r["leva_apertura"].iloc[2], 1.9)


def test_quote_con_tetto_del_25_per_cento():
    on = np.array([True, True, False])
    assert np.allclose(M.quote_uguali(on), [0.25, 0.25, 0])
    w = M.quote_inverso_vol(np.ones(6, bool), np.array([0.001, 1, 1, 1, 1, 1.0]))
    assert np.isclose(w[0], 0.25) and np.allclose(w[1:], 0.15)


def test_costi_di_cambio():
    p = finto(n=2, T=10)
    p["L"], p["R"], p["c"] = np.array([1.0, 2.0]), np.zeros((10, 2)), np.zeros(10)
    r = M.simula(p, {1: np.array([0.4, 0.2]), 5: np.array([0.0, 0.4])}, 1, debito=0.0)
    assert np.isclose(r["costo"].iloc[0], 0.0005 * (0.4 + 0.2 * 2))
    E = 1 - 0.0005 * 0.8
    assert np.isclose(r["costo"].iloc[4], 0.0005 * (0.4 * 1 + abs(0.4 * E - 0.2) * 2) / E)


def test_una_strategia_sempre_accesa_ridà_la_sua_serie():
    p = finto(n=1, T=200)
    r = M.simula(p, {t: np.array([1.0]) for t in (10,)}, 10, spesa=0.0, debito=0.0)
    assert np.allclose(r["x"].to_numpy(), p["R"][10:, 0])
