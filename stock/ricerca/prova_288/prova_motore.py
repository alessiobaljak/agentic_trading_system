"""Controllo del motore del conto su prezzi inventati (nessun dato vero). Uso: python3 -m stock.ricerca.prova_288.prova_motore"""
import numpy as np, pandas as pd
from stock.ricerca.prova_288.conto import gira

K = pd.bdate_range("2020-01-01", periods=5)
P = np.array([[10, 20], [10, 20], [11, 20], [11, 18], [11, 18]], float)
M = dict(K=K, P=P, RAW=P.copy(), spy=np.full(5, 100.0), spy_raw=np.full(5, 100.0), entrate={1: (P[1], P[1])})
W = np.array([[0.5, 0.5]])
out, D = gira(M, {1: W}, {0: 1.0, 1: 0.0})
atteso = [0.0, 0.05, -0.04762, 0.0]
assert np.allclose(out[:, 0], atteso, atol=3e-3), out[:, 0]
assert 0 < D["spese"] < 30 and D["forzate"] == 0 and D["interessi"] < 0.01
out2, D2 = gira(M, {1: W}, {1: -1.0})
assert D2["prestito"] > 0 and D2["spy_quote_minime"] in (99, 100), D2
assert np.allclose(out2[1:, 0].sum(), out[1:, 0].sum(), atol=5e-3)
print("motore a posto:", np.round(out[:, 0], 5).tolist(), "spese", round(D["spese"], 2), "| corto SPY quote", D2["spy_quote_minime"], "prestito", round(D2["prestito"], 2))
