"""Test brevi della prova 192 (dati finti)."""
import numpy as np, pandas as pd
from stock.ricerca.prova_192 import prova as P

CAL = pd.bdate_range("2019-01-01", periods=600)


def finti(seme=1):
    rng = np.random.default_rng(seme); giorni = pd.bdate_range("2008-01-01", CAL[-1])
    vix = pd.Series(rng.uniform(10, 40, len(giorni)), index=giorni)
    return vix, pd.Series(rng.uniform(1, 3, len(CAL)), index=CAL), pd.Series(rng.uniform(0, .02, len(CAL)), index=CAL)


def test_il_futuro_non_cambia_lo_stato_di_g():
    vix, dist, mov = finti(); S, _ = P.stati(vix, dist, mov)
    for i in (100, 300, 450):
        g = CAL[i]; v, d, m = vix.copy(), dist.copy(), mov.copy()
        v[v.index >= g] = 500; m[m.index >= g] = 9; d[d.index > g] = 99          # la distanza di g e' nota alle 15:45 di g
        S2, _ = P.stati(v, d, m); assert S2.loc[g].tolist() == S.loc[g].tolist()
        assert P.stati(vix.where(vix.index < g, 0), dist.iloc[:i + 1], mov.iloc[:i])[0].loc[g].tolist() == S.loc[g].tolist()


def test_distanza_e_movimento_non_usano_y_e_chiusura_di_g():
    rng = np.random.default_rng(2); g = CAL[:3].repeat(80)
    Z = pd.DataFrame({"g": g, "sim": [f"S{i % 80}" for i in range(240)], "V2": rng.normal(size=240), "P1": 10.0, "ch": 10.0, "y": rng.normal(0, .01, 240), "giu": 0.0, "giorni": 1.0})
    W = Z.copy(); dopo = W.g >= CAL[1]; W.loc[dopo, ["y", "ch"]] = [.5, 77.0]
    assert np.allclose(P.distanza(Z), P.distanza(W))
    assert P.movimento(Z)[CAL[0]] == P.movimento(W)[CAL[0]]


def test_costo_del_cambio():
    x, camb = P.serie([False, False, True, True, False], np.full(5, .01), np.full(5, .02))
    assert camb.tolist() == [True, False, True, False, True]
    assert np.allclose(x, [.0198, .02, .0098, .01, .0198])
