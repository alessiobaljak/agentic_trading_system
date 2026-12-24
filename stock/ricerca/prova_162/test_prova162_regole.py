"""Controlli brevi della prova 162 su dati finti: nessuno sguardo avanti, posizioni, portafoglio e spese."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_162 import prova as q


def finti(T=320, N=130, seme=1):
    g = np.random.default_rng(seme)
    cal = pd.bdate_range("2016-01-04", periods=T); col = pd.Index([f"S{j:03d}" for j in range(N)])
    C = pd.DataFrame(50 * np.exp(np.cumsum(g.normal(0, 0.02, (T, N)), axis=0)), cal, col)
    O = C.shift(1).fillna(50) * (1 + g.normal(0, 0.01, (T, N)))
    V = pd.DataFrame(g.integers(1000, 100000, (T, N)).astype(float), cal, col)
    P = (O + C) / 2
    return {"cal": cal, "col": col, "O": O, "C": C, "V": V, "rawC": C.copy(), "rawV": V.copy(), "praw": P.copy(), "P": P,
            "ins": pd.DataFrame(True, cal, col)}


def test_i_dati_d_ingresso_non_vedono_il_futuro():
    d = finti()
    for gamba in q.GAMBE:
        X, ii, jj = q.matrice(d, gamba, q.idonei(d)[gamba])
        i = 300
        t = {k: (v.iloc[:i + 1].copy() if isinstance(v, pd.DataFrame) else v) for k, v in d.items()}
        t["cal"] = d["cal"][:i + 1]
        for k in ("C", "V", "rawC", "rawV") + (() if gamba == "NOTTE" else ("O", "P", "praw")):
            t[k].iloc[i] = np.nan
        X2, i2, j2 = q.matrice(t, gamba, q.idonei(t)[gamba])
        assert (ii == i).sum() == 130
        assert np.array_equal(jj[ii == i], j2[i2 == i])
        assert np.array_equal(X[ii == i], X2[i2 == i])


def test_bersaglio_notte_e_la_notte_dopo_meno_la_mediana():
    d = finti()
    el = q.idonei(d)["NOTTE"]
    y = q.bersaglio(d, "NOTTE", el)
    r = d["O"].iloc[101] / d["C"].iloc[100] - 1
    assert np.allclose(y[100], np.clip(r - r.median(), -0.05, 0.05))


def test_allenamento_solo_anni_prima_meno_cinque_giorni():
    d = finti(T=600)
    ii = np.arange(600)
    g = q.giorni_allenamento(d["cal"], ii, 2017)
    fine_2016 = int((d["cal"].year == 2016).sum())
    assert g[-1] == fine_2016 - 6 and g[0] == 0


def test_posizione():
    a = np.array([[3.0, 1.0, np.nan, 2.0, 9.0]])
    el = np.array([[True, True, True, True, False]])
    assert np.allclose(q.posizione(a, el), [[0.5, -0.5, 0.0, 0.0, 0.0]])


def test_portafoglio_e_spese():
    d = finti(T=10)
    score = np.tile(np.arange(130, dtype=float), (10, 1))
    scambi = pd.DataFrame(1.0, d["cal"], d["col"])
    tassi = {"top100": (0.0, 0.0), "altre": (0.0, 0.0)}
    s = q.serie_gamba("GIORNO", score, d, scambi, tassi)
    r = (d["C"] / d["O"] - 1).iloc[3].to_numpy()
    atteso = 0.01 * (r[80:].sum() - r[:50].sum()) - q.SEC
    assert abs(s.iloc[3] - atteso) < 1e-12
    piu = q.serie_gamba("GIORNO", score, d, scambi, tassi, extra=0.0005)
    assert np.allclose(s - piu, 0.001)          # 0,05% per lato x due lati x lordo 1,0
    n = q.serie_gamba("NOTTE", score, d, scambi, tassi)
    assert n.index[0] == d["cal"][1] and len(n) == 9


def test_niente_periodo_chiuso_nelle_serie():
    f = q.RIS / "serie.csv"
    if f.exists():
        assert pd.read_csv(f, parse_dates=["giorno"])["giorno"].max() <= pd.Timestamp("2024-12-31")
