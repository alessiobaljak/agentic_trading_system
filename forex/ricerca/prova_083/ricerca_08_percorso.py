"""Ricerca 8: percorso medio cumulato (punti base) attorno all'inizio del mese, ore 3, 7, 11, 15 di New York, per coppia e per pezzo di anni."""
import numpy as np, pandas as pd, sys
from forex.ricerca.prova_083.base import pannello
from forex.ricerca.prova_083.comune import *
L = lab(); g = L.g[L.g >= "2012"]; cop = sys.argv[1].split(","); segno = float(sys.argv[2]) if len(sys.argv) > 2 else -1
s = pd.Series(1, g); m = [g.year, g.month]; da = s.groupby(m).cumsum(); mese = pd.Series(g.year * 12 + g.month, g); ini = np.flatnonzero((da == 1).to_numpy())
ore = (3, 7, 11, 15); T = {}
for c in cop:
    d = pannello(c); M = np.column_stack([np.log(d.xs(h, level="h").o.reindex(g).to_numpy()) for h in ore]); M = pd.DataFrame(M).ffill(axis=0).to_numpy(); righe = {}
    for i in ini:
        if i < 9 or i + 8 >= len(g): continue
        base = M[i - 7, 2]; righe[g[i]] = segno * (M[i - 7:i + 8].reshape(-1) - base) * 1e4
    T[c] = pd.DataFrame(righe).T
idx = [f"{k if k < 0 else k + 1}h{h}" for k in range(-7, 8) for h in ore]; Z = {}
for c, t in T.items():
    t.columns = idx; a = t.index.year; Z[c + " 13-15"] = t[a <= 2015].mean(); Z[c + " 16-20"] = t[a >= 2016].mean(); Z[c + " 16-18"] = t[(a >= 2016) & (a <= 2018)].mean(); Z[c + " 19-20"] = t[a >= 2019].mean()
print(pd.DataFrame(Z).round(0).astype(int).to_string())
