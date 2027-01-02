"""Ricerca 21: il ciclo fra una riunione della Federal Reserve e l'altra (giorni lavorativi dalla riunione), sei valute contro dollaro, euro, lira e Europa; media z e t per pezzo."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083 import modello as mo
c = ar.calendario_economico(); G = mo.lavorativi(); G = G[(G >= "2007-01-01") & (G <= ar.FINE)]
def date(v, t): x = pd.DatetimeIndex(sorted(set(c[(c.Currency == v) & c.Event.str.contains(t, regex=True)].giorno))); return x
fed = date("USD", "^Federal Funds Rate"); print("riunioni per anno", pd.Series(1, fed).groupby(fed.year).sum().to_dict()); u = ar.riunioni(); f2 = pd.DatetimeIndex(u[u.banca == "FED"].data); print("diverse dal file delle banche 2016-2020:", sorted(set(f2) ^ set(fed[fed.year >= 2016])))
COP = "USDSEK USDNOK USDPLN USDZAR USDMXN USDSGD EURUSD USDTRY EURPLN EURHUF EURCZK USDJPY AUDUSD".split(); z, _ = mo.unita(COP); z = z.reindex(G) * pd.Series({p: 1 if p in ("EURUSD", "AUDUSD") else -1 for p in COP}); Z = pd.DataFrame({"SEI": z[COP[:6]].mean(axis=1), "EUR": z.EURUSD, "TRY": z.USDTRY, "CE": z[COP[8:11]].mean(axis=1), "JPY": z.USDJPY, "AUD": z.AUDUSD}); Z = Z - Z.mean()
i = np.searchsorted(G, fed); dal = np.full(len(G), 99)
for k in i[::1]:
    if k < len(G): n = np.arange(k, min(len(G), k + 45)); dal[n] = n - k
al = np.full(len(G), 99)
for k in i[::-1]:
    if k < len(G): n = np.arange(max(0, k - 12), k + 1); al[n] = k - n
sett = pd.Series(np.where(al <= 1, -1, np.where(al <= 6, -2, np.where(dal <= 3, 0, np.where(dal <= 8, 1, np.where(dal <= 13, 2, np.where(dal <= 18, 3, np.where(dal <= 23, 4, np.where(dal <= 28, 5, np.where(dal <= 33, 6, 7))))))))), G)
for a, b in (("2007", "2011"), ("2012", "2015"), ("2016", "2020"), ("2007", "2020")):
    x = Z[a:b].groupby(sett[a:b]); t = x.mean() / x.std() * np.sqrt(x.count()); print(a, b); print(t.round(1).T.to_string())
gg = pd.Series(np.where(al <= 6, -al, np.minimum(dal, 20)), G); x = Z.groupby(gg); print((x.mean() / x.std() * np.sqrt(x.count())).round(1).T.to_string())
