"""Test della prova 218 su dati finti (piu' un confronto col motore della 217)."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_217 import motore as M
from stock.ricerca.prova_218 import clima as K
from stock.ricerca.prova_218 import prova as P

NOMI = ["13", "20", "35", "50", "56", "60", "61", "88", "96", "116", "153", "176"]


def finto(T=900, seme=1):
    rng = np.random.default_rng(seme)
    cal = pd.bdate_range("2018-01-01", periods=T)
    R = rng.normal(0.0003, 0.01, (T, 12))
    primo = np.array([0] * 10 + [100, 200])
    for j in range(12):
        R[:primo[j], j] = 0
    k = (np.arange(T) // 40) % 4
    return {"cal": cal, "R": R, "primo": primo, "nomi": NOMI, "L": np.array([1, 1, 1, 1, 1, 1.5, 2.5, 1, 1, 1.25, 2, 1.0]),
            "cassa": np.array([False] * 5 + [True, False, True, True, True, True, False]), "spy": rng.normal(0.0004, 0.01, T), "c": np.full(T, 0.0001),
            "clima_noto": K.sfasa(k, 1), "clima_giorno": K.sfasa(k, 2)}


def mercato(n=600):
    idx = pd.bdate_range("2000-01-03", periods=n)
    rng = np.random.default_rng(3)
    return pd.Series(100 * np.cumprod(1 + rng.normal(0, 0.01, n)), idx), pd.Series(rng.uniform(10, 40, n), idx)


def test_clima_non_usa_dati_dopo_d_meno_1():
    spy, vix = mercato()
    base = K.sfasa(K.clima_in_chiusura(spy, vix).clima.to_numpy(), 1)
    D = 450
    s2, v2 = spy.copy(), vix.copy()
    s2.iloc[D:] *= 3
    v2.iloc[D:] = 90
    assert np.array_equal(K.sfasa(K.clima_in_chiusura(s2, v2).clima.to_numpy(), 1)[:D + 1], base[:D + 1])


def test_quote_non_usano_dati_dopo_d_meno_1():
    p = finto()
    D = 700
    q = finto()
    q["R"][D:] = 0.5
    q["spy"][D:] = -0.5
    q["c"][D:] = 0.3
    q["clima_giorno"][D:] = 0
    for on_p, on_q in ((P.accese_tabella(p, [D], [p["clima_noto"][D]]), P.accese_tabella(q, [D], [q["clima_noto"][D]])),
                       (P.accese_imparata(p, [D]), P.accese_imparata(q, [D]))):
        assert np.array_equal(on_p, on_q)
        assert np.allclose(M.decidi(D, p, on_p[0], True, "uguali", K.TETTO)["q"], M.decidi(D, q, on_q[0], True, "uguali", K.TETTO)["q"])


def test_tetto_di_leva():
    p = finto()
    p["R"] *= 0.05                                    # paniere calmissimo: m voluto enorme
    dec = list(range(300, 890, 5))
    sim, scelte = P.esegui(p, dec, 302, P.accese_tabella(p, dec, [int(p["clima_noto"][D]) for D in dec]), True)
    assert max((z["q"] * p["L"]).sum() for z in scelte) <= M.LEVA_RIENTRO + 1e-9
    assert any(z["m"] < z["m_voluto"] for z in scelte)
    assert sim["leva_apertura"].max() <= M.LEVA_MAX + 1e-6


def test_una_strategia_al_cento_per_cento_ridà_la_sua_serie():
    p = finto()
    p["L"] = np.ones(12)
    dec = list(range(300, 890, 5))
    on = np.zeros((len(dec), 12), dtype=bool)
    on[:, 3] = True
    sim, _ = P.esegui(p, dec, 302, on, False, tetto=None, spesa=0.0)
    assert np.allclose(sim["x"].to_numpy(), p["R"][302:, 3], atol=1e-12)


def test_parti_uguali_mensili_come_il_motore_della_217():
    p = finto()
    dec = M.decisioni(p["cal"])
    dec = [D for D in dec if D >= 300]
    t0 = dec[0] + 2
    mio = P.parti_uguali(p, dec, t0, True, minimo=M.MINIMO_STORIA)[0]["x"]
    ordini = {D + 2: M.decidi(D, p, M.disponibili(D, p["primo"]), True, "uguali", None)["q"] for D in dec}
    assert np.allclose(mio.to_numpy(), M.simula(p, ordini, t0)["x"].to_numpy(), atol=1e-14)
