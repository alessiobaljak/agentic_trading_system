"""Ricerca 32: percorso orario della valuta estera contro dollaro dopo la Federal Reserve (ore di New York), 2013-2020, punti base cumulati dalle 11:00 del giorno della riunione."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083.base import pannello
from forex.ricerca.prova_083.comune import *
c = ar.calendario_economico(); fed = sorted(set(c[(c.Currency == "USD") & c.Event.str.contains("^Federal Funds Rate", regex=True)].giorno)); L = lab(); g = L.g; fed = [d for d in fed if d.year >= 2013 and d not in (pd.Timestamp("2020-03-03"), pd.Timestamp("2020-03-16"))]
ORE = (3, 7, 9, 11, 13, 15); out = {}; ev = {}
for p in "USDSEK USDNOK USDPLN USDHUF USDCZK USDZAR USDMXN USDSGD USDTRY EURUSD AUDUSD GBPUSD EURPLN EURHUF EURSEK EURNOK".split():
    d = pannello(p); M = np.column_stack([np.log(d.xs(h, level="h").o.reindex(g).to_numpy()) for h in ORE]); M = pd.DataFrame(M).ffill().to_numpy(); s = 1 if p in ("EURUSD", "AUDUSD", "GBPUSD") else -1; r = {}
    for f in fed:
        i = g.get_loc(f)
        if i + 13 >= len(g): continue
        r[f] = s * (M[i - 2:i + 13].reshape(-1) - M[i, 3]) * 1e4
    ev[p] = pd.DataFrame(r).T; out[p] = ev[p].mean()
T = pd.DataFrame(out); T.index = [f"{k}h{h}" for k in range(-2, 13) for h in ORE]; T["SEI"] = T["USDSEK USDNOK USDPLN USDZAR USDMXN USDSGD".split()].mean(axis=1); S = sum(ev[p] for p in "USDSEK USDNOK USDPLN USDZAR USDMXN USDSGD".split()) / 6; S.columns = T.index; T["S13-16"] = S[S.index.year <= 2016].mean(); T["S17-20"] = S[S.index.year >= 2017].mean(); print(T.round(0).astype(int).to_string())
for e in ("1h3", "1h7", "1h9", "1h11", "1h15", "2h3", "2h11", "3h11"):
    for u in ("6h11", "7h11", "8h3", "8h11", "9h11"): x = S[u] - S[e]; print(e, u, round(x.mean(), 1), round(x.mean() / x.std() * np.sqrt(len(x)), 1), end=" | ")
    print()
