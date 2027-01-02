"""Ricerca 7: le valute dell'Europa centrale intorno all'inizio del mese, giorno per giorno (11:00-11:00 di New York), punti base, per anno."""
import numpy as np, pandas as pd
from forex.ricerca.prova_083.comune import *
L = lab(); g = L.g; s = pd.Series(1, g); m = [g.year, g.month]; da = s.groupby(m).cumsum(); fi = da - s.groupby(m).transform("sum") - 1; pos = pd.Series(np.where(fi >= -6, fi, np.minimum(da, 8)), g)
F = -L.F * 1e4
for p in "EURHUF EURPLN EURCZK USDHUF USDPLN USDCZK EURSEK EURNOK USDMXN USDZAR USDTRY USDSGD".split():
    x = F[p].clip(-300, 300); q = x.groupby(pos).agg(["mean", "std", "count"]); t = q["mean"] / q["std"] * np.sqrt(q["count"]); a = x.groupby(pos).mean().round(1)
    print(p, "bp", " ".join(f"{k}:{v:.1f}({t[k]:.1f})" for k, v in a.items()))
for p in "EURHUF EURPLN EURCZK".split():                 # comprare alle 11 del giorno x, chiudere alle 11 del giorno y
    for a, b in ((-3, 3), (-2, 3), (-1, 3), (-1, 4), (-1, 5), (-2, 4)):
        k = pos.isin([z for z in range(a, b) if z != 0]); z = F[p][k]; y = z.groupby(z.index.year).sum() / 12; print(p, a, b, "bp al mese", y.round(1).to_dict())
