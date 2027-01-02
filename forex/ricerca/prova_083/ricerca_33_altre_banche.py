"""Ricerca 33: le altre banche centrali: la loro valuta e i nostri panieri nei giorni attorno alla riunione, 2016-2020 (BCE e Inghilterra anche 2007-2015 dal calendario economico)."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083 import modello as mo
u = ar.riunioni(); u["data"] = pd.to_datetime(u.data); c = ar.calendario_economico(); G = mo.lavorativi("2006-01-02"); G = G[G <= ar.FINE]
COP = "EURSEK EURNOK USDSEK USDNOK EURPLN EURHUF EURCZK USDPLN USDZAR USDMXN USDSGD EURUSD GBPUSD USDJPY AUDUSD USDCHF".split(); z, _ = mo.unita(COP); z = z.reindex(G) * pd.Series({p: 1 if p in ("EURUSD", "GBPUSD", "AUDUSD") else -1 for p in COP}); z["PANIERE"] = z["USDSEK USDNOK USDPLN USDZAR USDMXN USDSGD".split()].mean(axis=1) * 1.35; z["CE"] = z[["EURPLN", "EURHUF", "EURCZK"]].mean(axis=1) * 1.4; z = (z - z.rolling(500, min_periods=100).mean().shift(1)).fillna(0)
def cal(v, t): return pd.DatetimeIndex(sorted(set(c[(c.Currency == v) & c.Event.str.contains(t, regex=True)].giorno)))
E = {"RIKSBANK": (pd.DatetimeIndex(u[u.banca == "RIKSBANK"].data), ["EURSEK", "USDSEK", "EURNOK", "PANIERE"]), "NORGES": (pd.DatetimeIndex(u[u.banca == "NORGES"].data), ["EURNOK", "USDNOK", "EURSEK", "PANIERE"]), "BCE": (cal("EUR", "^Minimum Bid Rate|^Main Refinancing Rate"), ["EURUSD", "PANIERE", "CE", "EURSEK", "EURNOK"]), "BOE": (cal("GBP", "^Official Bank Rate"), ["GBPUSD", "PANIERE", "CE"]), "BOJ": (pd.DatetimeIndex(u[u.banca == "BOJ"].data), ["USDJPY", "PANIERE"]), "RBA": (cal("AUD", "^Cash Rate"), ["AUDUSD", "PANIERE", "USDSGD"]), "SNB": (pd.DatetimeIndex(u[u.banca == "SNB"].data), ["USDCHF", "PANIERE"]),
     "VERBALI FED": (cal("USD", "^FOMC Meeting Minutes"), ["PANIERE", "EURUSD", "CE"])}
for n, (d, cop) in E.items():
    i = G.searchsorted(d); i = np.unique(i[(i > 10) & (i + 15 < len(G))]); an = G[i].year
    for p in cop:
        s = np.cumsum(z[p].to_numpy()); r = []
        for a, b in ((-5, 0), (0, 1), (1, 4), (1, 8), (4, 8), (8, 13)):
            y = s[i + b] - s[i + a]; t = lambda q: round(q.mean() / q.std() * np.sqrt(len(q)), 1) if len(q) > 7 else "-"; r.append(f"{a + 1}..{b}: {t(y)} ({t(y[an <= 2011])},{t(y[(an > 2011) & (an <= 2015)])},{t(y[an > 2015])})")
        print(n, len(i), p, " | ".join(r))
