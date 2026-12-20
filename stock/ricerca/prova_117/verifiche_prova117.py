"""Controlli della prova 117 (si lanciano a mano: pytest -q stock/ricerca/prova_117/verifiche_prova117.py).
V1 = prova 13, pesi dentro i settori, permutazione a caso, beta senza sguardo avanti, niente dal 2025, conto mai sotto zero."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_117 import prova as Q

RIS = Q.RIS


def test_v1_coincide_con_la_13():
    from stock.ricerca.prova_013 import prova as p13
    v13 = pd.read_csv(p13.RIS / "serie_1.csv", index_col="giorno", parse_dates=True)["netto"]
    v1 = pd.read_csv(RIS / "serie_V1.csv", index_col=0, parse_dates=True)["netto"]
    assert len(v1) == len(v13) and (v1 - v13).abs().max() < 1e-12


def test_pesi_e_conto():
    for n in ("V1", "V2", "V3", "V4", "V5", "V6"):
        d = pd.read_csv(RIS / f"serie_{n}.csv", index_col=0, parse_dates=True)
        assert d.index.max() <= pd.Timestamp("2024-12-31")
        assert (d["netto"] > -1).all() and (np.cumprod(1 + d["netto"]) > 0).all()
        assert d["peso_corto"].between(0.25, 1.0).all()
        if n in ("V1", "V2", "V3", "V6"):
            assert (d["peso_corto"] == 0.5).all()
        assert (d["K"] * 2 == d["n_pos"]).all()


def test_permutazione_stesse_dimensioni_e_seme():
    c2 = np.array([-1, 10, 10, 20, 20, 20, -1, 30])
    a, b = Q.codici_a_caso(c2), Q.codici_a_caso(c2)
    assert (a == b).all() and (a[c2 < 0] == -1).all() and sorted(a[c2 >= 0]) == sorted(c2[c2 >= 0])


def test_beta_non_guarda_il_futuro():
    g = np.random.default_rng(1); n = 400
    idx = pd.bdate_range("2018-01-01", periods=n)
    y = pd.Series(g.normal(size=n) * 0.01, index=idx); x = pd.DataFrame({"A": 1.2 * y + g.normal(size=n) * 0.005})
    b = Q.beta_notte(x, y)
    x2 = x.copy(); x2.iloc[350:] = 5.0; y2 = y.copy(); y2.iloc[350:] = 0.3
    assert np.allclose(Q.beta_notte(x2, y2)[300], b[300], equal_nan=True) and abs(b[300, 0] - 1.2) < 0.3
