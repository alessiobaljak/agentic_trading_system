"""Conta le operazioni e la copertura delle notti: nessun rendimento."""
import numpy as np, pandas as pd
from forex.ricerca.prova_006 import motore as m
N = m.notti()
for c in m.COPPIE:
    s, P = m.escursioni(c, N); mins = np.array([b - a for _, a, b in P])
    print(c, "notti", len(N), "senza P0", sum(p is None for p, _, _ in P), "con <210 min", int((mins < 210).sum()), "mediana minuti", int(np.median(mins)))
for v in m.VERSIONI:
    ops, k = m.operazioni(v)
    print(v, len(ops), round(len(ops) / 9), "l'anno", k)
