import numpy as np, pandas as pd
from stock.ricerca.prova_197 import prova as P
from stock.ricerca.prova_194 import prova as P4


def _tavola(n=120, seme=3):
    r = np.random.default_rng(seme); return pd.concat([pd.DataFrame({"g": g, "sim": [f"T{i}" for i in range(n)], "y": r.normal(0, .01, n), "giorni": 1.0, "giu": 0.0, "V2": r.normal(0, .001, n), "P1": r.uniform(5, 300, n)}) for g in pd.bdate_range("2024-03-04", periods=3)], ignore_index=True).assign(ch=lambda d: d.P1)


def test_con_25_per_lato_rifa_la_194():
    z = _tavola(); a, _ = P.serie(z, 25); b, _ = P4.serie(z, "176"); c, _ = P.serie(z, 25, True); d, _ = P4.serie(z, "V0"); assert np.allclose(a, b) and np.allclose(c, d)


def test_dieci_per_lato_e_conto_a_mano():
    z = _tavola(); x, f = P.serie(z, 10); g = z.g.min(); y = f[f.g == g]; assert (y.lato == 1).sum() == (y.lato == -1).sum() == 10
    q = np.floor(1500 / (y.P1 * 1.01)); pl = (q * y.P1 * (y.lato * y.y - P.Q.SEC - (y.lato < 0) * P.Q.PRESTITO / 360 - 2e-4) - 2 * .0043 * q).sum(); assert np.isclose(y.pl.sum(), pl)
