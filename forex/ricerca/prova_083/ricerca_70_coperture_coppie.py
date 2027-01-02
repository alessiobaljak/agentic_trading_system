"""Ricerca 70: coperture di fine mese coppia per coppia (borsa americana del mese -> dollaro negli ultimi giorni): t, punti base per unita' di segnale, anni; ore 9 e 11."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083 import ricette as rc
from forex.ricerca.prova_083.comune import lab, volat
I = np.log(ar.indici()); COP = "USDSEK USDNOK USDPLN USDHUF USDCZK USDZAR USDMXN USDSGD USDDKK EURUSD GBPUSD AUDUSD USDJPY USDCAD USDCHF".split()
for ora in (9, 11):
    L = lab(ora); g = L.g; U = I.USD.reindex(g, method="ffill"); v = volat(L); s = pd.Series(1, g); q = [g.year, g.month]; da = s.groupby(q).cumsum(); fi = da - s.groupby(q).transform("sum") - 1; F = pd.DataFrame({p: (1 if p in ("EURUSD", "GBPUSD", "AUDUSD") else -1) * L.F[p] for p in COP}) * 1e4; F["PANIERE"] = F[rc.PAESI].mean(axis=1); F["EUROPA"] = F[["USDSEK", "USDNOK", "USDPLN", "USDHUF", "USDCZK"]].mean(axis=1)
    for dec, esce in ((-4, -1), (-3, -1), (-3, 1), (-5, -1)):
        r = []
        for i in np.flatnonzero((fi == dec).to_numpy()):
            k0 = i - int(da.iloc[i]); j = i - dec + (esce if esce < 0 else esce - 1)
            if k0 < 0 or j >= len(g) or g[i] < pd.Timestamp("2014-12-15"): continue
            r.append([g[i].year, U.iloc[i - 1] - U.iloc[k0], *F.iloc[i:j].sum()])
        r = pd.DataFrame(r, columns=["anno", "m", *F.columns]).dropna(); z = (r.m / .035).clip(-2, 2); y = r[list(F.columns)].mul(z, axis=0); print(ora, dec, esce, len(r), "| t:", (y.mean() / y.std() * np.sqrt(len(y))).round(1).to_dict()); print("    punti base medi per mese:", y.mean().round(0).astype(int).to_dict()); print("    EUROPA per anno", y.EUROPA.groupby(r.anno).sum().round(0).to_dict(), "PANIERE", y.PANIERE.groupby(r.anno).sum().round(0).to_dict())
