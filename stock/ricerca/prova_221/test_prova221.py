"""Il conto della 221 su prezzi inventati: nessun dato vero."""
import numpy as np, pandas as pd
from stock.ricerca.prova_221 import prova as P


def finti(T=8):
    cal = pd.bdate_range("2020-01-06", periods=T)
    c = np.column_stack([100 * 1.01 ** np.arange(T), np.full(T, 50.0)])
    M = {"C": pd.DataFrame(c, cal), "O": pd.DataFrame(c / np.array([1.005, 1.0]), cal), "CR": pd.DataFrame(c, cal)}
    s = pd.DataFrame({k: np.full(T, 100.0) for k in ("O", "C", "OR", "CR")}, index=cal)
    u = pd.DataFrame({"i": [0], "j": [0], "posto": [1]})
    return P.Dati(cal, u, M, s)


def test_un_evento_senza_costi():
    D = finti(); x, c = P.conto(D, [2], [0], N=3, coperta=True, costi=False)
    # 5% del conto comprato all'apertura, riportato al 5% a ogni apertura, venduto alla chiusura della terza seduta
    E = 10000.0
    a = 0.05 * E; E += a * (D.C[2, 0] / D.O[2, 0] - 1)
    v = a * D.C[2, 0] / D.O[2, 0]
    for t in (3, 4):
        g = v * (D.O[t, 0] / D.C[t - 1, 0] - 1); E += g
        v = 0.05 * E; E += v * (D.C[t, 0] / D.O[t, 0] - 1); v *= D.C[t, 0] / D.O[t, 0]
    assert abs(c["finale"] - E) < 1e-6 and c["margine"] == 0 and x.iloc[5:].abs().max() < 1e-12


def test_copertura_quote_intere_prestito_e_costi():
    D = finti(); _, c = P.conto(D, [2], [0], N=3, coperta=True)
    _, z = P.conto(D, [2], [0], N=3, coperta=True, costi=False)
    assert c["finale"] < z["finale"] and c["prestito"] > 0
    assert c["costi"] > 0


def test_versione_c_tiene_il_resto_in_spy():
    D = finti(); _, c = P.conto(D, [], [], N=40, coperta=False, costi=False)
    assert abs(c["finale"] - 10000) < 1e-6 and c["lordo"] > 0.99
