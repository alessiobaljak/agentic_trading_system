"""Ricerca 51: le corone svedese e norvegese a cavallo della fine dell'anno, anno per anno (punti base contro euro), cambi BCE 1999-2020 e percorso orario 2013-2020."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083 import modello as mo
from forex.ricerca.prova_083.base import pannello
G = mo.lavorativi(); G = G[G <= ar.FINE]; l = mo.cambi(G); r = pd.DataFrame({"SEK": l.SEK, "NOK": l.NOK, "PLN": l.PLN, "HUF": l.HUF, "CZK": l.CZK, "USD": l.USD, "GBP": l.GBP, "AUD": l.AUD}) * 1e4
ini = [int(np.flatnonzero(G.year == y)[0]) for y in range(2000, 2021)]; o = {}
for c in r:
    for a, b in ((-8, -2), (-5, -2), (-2, 1), (-2, 2), (-2, 4), (-3, 1), (1, 6)): v = np.array([r[c].iloc[i + b] - r[c].iloc[i + a] for i in ini]); o[(c, f"{a}:{b}")] = [round(v.mean(), 1), round(v.mean() / v.std(ddof=1) * np.sqrt(len(v)), 1), int((v > 0).sum()), *v.round(0).astype(int)]
print(pd.DataFrame(o, index=["media", "t", "anni su"] + [str(y) for y in range(2000, 2021)]).T.to_string())
