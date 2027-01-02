"""Ricerca 61: nei sette giorni dopo la Fed conviene tagliare presto chi perde o prendere presto il guadagno? 1999-2020, paniere in volatilita' giornaliere; e concentrazione degli eventi."""
import numpy as np, pandas as pd
from forex.ricerca.prova_083 import modello as mo
from forex.ricerca.prova_083.ricerca_57_ricette_prima import FED
G = mo.lavorativi(); z, _ = mo.unita("USDSEK USDNOK USDPLN USDZAR USDSGD USDMXN".split(), G); b = z.mean(axis=1); b = b / b.rolling(250, min_periods=60).std(); x = b.fillna(0).to_numpy(); i = G.searchsorted(FED); i = i[(i > 120) & (i + 9 < len(x))]; M = np.array([x[k + 2:k + 9] for k in i]); an = G[i].year       # guadagno di chi ha comprato dollaro, giorno per giorno
for a, b_ in ((1999, 2009), (2010, 2020), (1999, 2020)):
    m = M[(an >= a) & (an <= b_)]; print(a, b_, "eventi", len(m), "media", m.sum(1).mean().round(2), "in guadagno", (m.sum(1) > 0).mean().round(2), "t senza togliere la media", (m.sum(1).mean() / m.sum(1).std() * np.sqrt(len(m))).round(1))
    for d in (1, 2, 3, 4):
        p, r = m[:, :d].sum(1), m[:, d:].sum(1); s = np.sqrt(d); print("  dopo", d, "giorni: se perde oltre 1", (p < -s).sum(), r[p < -s].mean().round(2), "| perde poco", r[(p >= -s) & (p < 0)].mean().round(2), "| guadagna poco", r[(p >= 0) & (p < s)].mean().round(2), "| guadagna oltre 1", r[p >= s].mean().round(2))
e = np.sort(M.sum(1))[::-1]; print("media senza i 5 migliori e i 5 peggiori", e[5:-5].mean().round(2), "; senza i 10 migliori", e[10:].mean().round(2), "; per anno", pd.Series(M.sum(1)).groupby(an).mean().round(1).to_dict())
