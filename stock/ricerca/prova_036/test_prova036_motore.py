import numpy as np
import pandas as pd

from stock.ricerca.prova_036 import prova as p


def _d(n=400, seed=0):
    rng = np.random.default_rng(seed)
    i = pd.bdate_range("2020-01-01", periods=n)
    return {"spy": pd.Series(100 * np.cumprod(1 + rng.normal(0, .01, n)), index=i), "VIX": pd.Series(rng.uniform(8, 30, n), index=i)}


def test_futuro_non_cambia_il_passato():
    d = _d()
    a = p.voti(d)
    d2 = {k: x.copy() for k, x in d.items()}
    for x in d2.values():
        x.iloc[300:] *= 3
    assert a.iloc[:300].equals(p.voti(d2).iloc[:300])


def test_peso_e_maggioranza():
    v = p.voti(_d())
    c, m = p.peso_segnale(v, "continuo").dropna(), p.peso_segnale(v, "maggioranza").dropna()
    assert c.between(0, 1).all() and set(m.unique()) <= {0.0, 1.0}
    assert (m == (c * 17 >= 8.999).astype(float)).all()


def test_ritardo_due_giorni_e_costi():
    s = pd.Series([1., 0, 0, 1, 0, 0], index=pd.bdate_range("2020-01-01", periods=6))
    pos = p.posizione(s)
    assert np.isnan(pos.iloc[1]) and pos.iloc[2] == 1 and pos.iloc[3] == 0
    x = p.simula(pos.fillna(0), pd.Series(0.0, index=s.index))
    assert abs(x.iloc[1] + p.LATO) < 1e-12          # acquisto di 1 alla chiusura del giorno 1
    assert abs(x.iloc[2] + p.LATO + p.SEC) < 1e-12  # vendita di 1 alla chiusura del giorno 2
