"""Ricerca 66: le riunioni della Fed di marzo, giugno, settembre e dicembre (fine trimestre vicina) contro le altre: dollaro nei sette giorni, 1999-2020, per pezzi; e spostando la finestra."""
import numpy as np, pandas as pd
from forex.ricerca.prova_083 import modello as mo
from forex.ricerca.prova_083.ricerca_57_ricette_prima import FED
G = mo.lavorativi(); z, _ = mo.unita("USDSEK USDNOK USDPLN USDZAR USDSGD USDMXN".split(), G); b = z.mean(axis=1); b = b / b.rolling(250, min_periods=60).std(); x = b.fillna(0).to_numpy(); g = z.index; i = g.searchsorted(FED); i = i[(i > 120) & (i + 22 < len(x))]; m = np.isin(g[i].month, (3, 6, 9, 12)); an = g[i].year; o = {}
for n, k in {"trimestre": m, "altre": ~m}.items():
    for a, c in ((1999, 2004), (2005, 2010), (2011, 2015), (2016, 2020), (1999, 2020)):
        j = i[k & (an >= a) & (an <= c)]; o[f"{n} {a}-{c}"] = {"eventi": len(j), **{f"{u}..{w}": f"{np.mean([x[q + u:q + w + 1].sum() for q in j]):.2f} ({(lambda v: v.mean() / v.std() * np.sqrt(len(v)))(np.array([x[q + u:q + w + 1].sum() for q in j])):.1f})" for u, w in ((-5, 0), (1, 1), (2, 4), (5, 8), (2, 8), (9, 13), (14, 18))}}
print(pd.DataFrame(o).T.to_string())
