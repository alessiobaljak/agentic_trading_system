"""Prova 081, quarto giro: il dollaro di un giorno dopo il dollaro di ieri, ora per ora, anno per anno; e di quali ore è fatto."""
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import lab
from forex.ricerca.prova_081.base import tavola
from forex.ricerca.prova_081.lab import G10, CAL, prezzi
ORE = [18, 20, 22, 0, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16]
P = {h: prezzi(h) for h in ORE}; D = pd.DataFrame({h: -P[h][G10].mean(axis=1) for h in ORE}).reindex(CAL)
def t(x, y):
    m = x.notna() & y.notna(); return np.corrcoef(x[m], y[m])[0, 1] * np.sqrt(m.sum())
R = []
for h in ORE:
    d = D[h].diff(); s = d / d.rolling(60, min_periods=20).std(); y = d.shift(-1); y = y / y.rolling(60, min_periods=20).std().shift(1).bfill()
    R.append({"ora": h, "tutto": t(s, y), **{a: t(s[str(a)], y[str(a)]) for a in range(2016, 2021)}, "k2": t(D[h].diff(2), y), "k3": t(D[h].diff(3), y), "k5": t(D[h].diff(5), y), "gg2dopo": t(s, y.shift(-1)), "gg3dopo": t(s, y.shift(-2))})
print(pd.DataFrame(R).set_index("ora").round(2).to_string())
# mattina e pomeriggio: pezzi del giorno che prevedono pezzi dopo (11:10 di oggi)
pz = {}; base = D[11]
for h0, h1, n in ((18, 3, "Asia"), (3, 7, "Londra"), (7, 11, "NY mattina")): pz[n] = D[h1] - D[h0]
pz["pomeriggio ieri"] = D[16].shift(1) - D[11].shift(1); pz["sera"] = D[18] - D[16].shift(1)
dopo = {"pom": D[16] - D[11], "sera": D[18].shift(-1) - D[16], "Asia": (D[3] - D[18]).shift(-1), "Londra": (D[7] - D[3]).shift(-1), "NY matt": (D[11] - D[7]).shift(-1), "tutto": D[11].shift(-1) - D[11]}
print(pd.DataFrame({a: {b: t(x, y) for b, y in dopo.items()} for a, x in pz.items()}).T.round(2).to_string())
