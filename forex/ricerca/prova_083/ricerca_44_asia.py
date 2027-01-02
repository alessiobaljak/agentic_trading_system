"""Ricerca 44: la spinta delle ore asiatiche, tolta la media (la differenza fra i prezzi si allarga alle 17:00 e sporca il prezzo di vendita) e con ore diverse; netto sul conto vero 2016-2020 e prezzo 2013-2020."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca.prova_083.base import pannello
from forex.ricerca.prova_083.comune import *
L = lab(9); g = L.g; v = volat(L); GR = {"SC": SC[:2], "SCusd": SC[2:], "CE": CE[:3], "CEusd": CE[3:], "EM": ["USDMXN", "USDZAR"], "TRY": ["USDTRY"], "SGD": ["USDSGD"], "G10": "EURUSD GBPUSD USDJPY USDCHF AUDUSD NZDUSD USDCAD EURGBP EURJPY EURCHF".split()}; ALL = sum(GR.values(), [])
CH = {}
for p in ALL: d = pannello(p); c = np.log(d.c.unstack("h").reindex(g)); CH[p] = c[[h for h in range(17, 24)] + list(range(0, 17))].ffill(axis=1)
def fra(h1, h2):                                    # dalla chiusura dell'ora h1 a quella dell'ora h2 dello stesso giorno di scambio (17 = prima ora); h1 None = chiusura di ieri
    return pd.DataFrame({p: c[h2] - (c[16].shift(1) if h1 is None else c[h1]) for p, c in CH.items()})
F = pd.DataFrame({p: (L.F[p] / v[p]).clip(-6, 6) for p in ALL}); righe = {}
def sh(x): return round(x.mean() / (x.std() + 1e-12) * 16.12, 2)
T = {"17-1": fra(None, 1), "18-1": fra(18, 1), "19-1": fra(19, 1), "20-1": fra(20, 1), "19-23": fra(19, 23), "23-1": fra(23, 1), "1-8": fra(1, 8), "8-11": fra(8, 11), "11-15": fra(11, 15), "19-7": fra(19, 7), "tutto": fra(None, 16)}
SEG = {}
for n, X in T.items():
    X = X / X.rolling(120, min_periods=40).std().shift(1)
    for dem in (0, 1):
        Y = X - (X.rolling(250, min_periods=60).mean().shift(1) if dem else 0)
        for k in (5, 20, 60):
            S = (Y.rolling(k).sum() / np.sqrt(k)).shift(1).clip(-2.5, 2.5); SEG[(n, dem, k)] = S; W = S.rolling(3).mean(); pn = (W * F).loc["2013-09":]; x = {gr: pn[c].mean(axis=1) for gr, c in GR.items()}; tot = pn[sum([GR[q] for q in ("SC", "CE", "EM", "SGD")], [])].mean(axis=1)
            righe[f"{n} {'senza media' if dem else ''} {k}"] = {**{gr: sh(y) for gr, y in x.items()}, "area(no TRY)": sh(tot), **{str(a): sh(tot[str(a)]) for a in range(2013, 2021)}}
print(pd.DataFrame(righe).T.to_string())
q = {}
for (n, dem, k) in (("19-1", 1, 5), ("19-1", 1, 20), ("19-1", 1, 60), ("18-1", 1, 20)):
    for gr in (["USDMXN", "USDZAR"], SC[:2], CE[:3], ["USDMXN", "USDZAR", "EURSEK", "EURNOK"], ["USDTRY"]): q[f"{n} {k} {'+'.join(gr)}"] = rischio(L, SEG[(n, dem, k)][gr].rolling(3).mean(), ogni=3)
print(tabella(L, q))
