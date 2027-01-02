"""Ricerca 75: dopo la fine del mese la spinta delle coperture torna indietro? Dalle 9:00 dell'ultimo giorno alle 9:00 dei giorni dopo, t e punti base, per valuta e per anno."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083 import ricette as rc
from forex.ricerca.prova_083.ricerca_49_vicine import dati
g = rc.lavorativi("2014-10-01"); g = g[g <= ar.FINE]; da, fi = rc.dal_fondo(g); P = rc.TUTTE + ["USDCZK", "USDHUF"]; D = dati(9, P); M = pd.DataFrame({p: -np.log(D[p].pu.reindex(g).ffill()) for p in P}) * 1e4; M["EUROPA"] = M[rc.EUROPA].mean(axis=1); M["SEI"] = M[rc.PAESI].mean(axis=1); u = np.log(ar.indici().USD.dropna()).reindex(g, method="ffill")
for quando in ("borsa fino a quattro giorni prima", "borsa di tutto il mese"):
    for a, b in ((-1, 2), (-1, 3), (-1, 4), (-1, 5), (-1, 7), (1, 4), (1, 5), (1, 8), (2, 6), (5, 10)):
        r = []
        for i in np.flatnonzero(fi == -1):
            k = i - int(da[i]); i0, i1 = i + (a if a > 0 else a + 1), i + b
            if k < 0 or i1 >= len(g): continue
            m = (u.iloc[i - 4] if "quattro" in quando else u.iloc[i - 1]) - u.iloc[k]; r.append([g[i].year, *(np.clip(m / .035, -2, 2) * (M.iloc[i1] - M.iloc[i0]))])
        r = pd.DataFrame(r, columns=["anno", *M.columns]).dropna(); y = r[list(M.columns)]; print(quando, a, b, len(r), "t", (y.mean() / y.std() * np.sqrt(len(y))).round(1).to_dict(), "bp EUROPA", round(y.EUROPA.mean()), "anni", y.EUROPA.groupby(r.anno).sum().round(0).astype(int).to_dict())
