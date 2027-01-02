"""Ricerca 37: date fisse calcolabili (fine trimestre, scadenze dei contratti a termine, terzo venerdi', feste americane, primo venerdi', meta' mese, fine anno) attorno a cui guardare cinque bersagli, 1999-2009 contro 2010-2020."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083 import modello as mo
G = mo.lavorativi(); G = G[G <= ar.FINE]; COP = "USDSEK USDNOK USDPLN USDZAR USDSGD USDMXN EURPLN EURHUF EURCZK EURSEK EURNOK AUDUSD USDTRY USDJPY EURUSD".split(); z, _ = mo.unita(COP); z = (-z).reindex(G); z["AUDUSD"] *= -1; z["EURUSD"] *= -1
def n(x): x = x - x.rolling(500, min_periods=100).mean().shift(1); return (x / x.rolling(250, min_periods=60).std()).fillna(0).to_numpy()
B = {"PANIERE": n(z[COP[:6]].mean(axis=1)), "CE": n(z[COP[6:9]].mean(axis=1)), "SC": n(z[COP[9:11]].mean(axis=1)), "EM": n(z[["USDZAR", "USDMXN", "USDTRY"]].mean(axis=1)), "JPY": n(z.USDJPY), "EUR": n(z.EURUSD), "ZAR/AUD": n(z.USDZAR - z.AUDUSD)}
mm = pd.period_range("1999-08", ar.FINE.strftime("%Y-%m"), freq="M"); trova = lambda d: G[G.searchsorted(d)] if G.searchsorted(d) < len(G) else None
def nth(p, wd, k): d = p.to_timestamp(); return d + pd.Timedelta(days=(wd - d.dayofweek) % 7 + 7 * (k - 1))
E = {"fine trimestre": [p.to_timestamp("M").normalize() for p in mm if p.month % 3 == 0], "fine mese non trimestre": [p.to_timestamp("M").normalize() for p in mm if p.month % 3], "mercoledi' dei contratti": [nth(p, 2, 3) for p in mm if p.month % 3 == 0], "terzo venerdi'": [nth(p, 4, 3) for p in mm], "primo venerdi'": [nth(p, 4, 1) for p in mm], "secondo venerdi'": [nth(p, 4, 2) for p in mm], "ringraziamento": [nth(p, 3, 4) for p in mm if p.month == 11], "4 luglio": [pd.Timestamp(y, 7, 4) for y in range(2000, 2021)], "lavoro": [nth(pd.Period(f"{y}-09"), 0, 1) for y in range(1999, 2021)], "fine anno": [pd.Timestamp(y, 12, 31) for y in range(1999, 2020)], "giorno 15": [pd.Timestamp(p.year, p.month, 15) for p in mm], "giorno 20": [pd.Timestamp(p.year, p.month, 20) for p in mm], "giorno 25": [pd.Timestamp(p.year, p.month, 25) for p in mm]}
E["pasqua"] = [pd.Timestamp(x) for x in pd.to_datetime([f"{y}-{d}" for y, d in zip(range(2000, 2021), "04-23 04-15 03-31 04-20 04-11 03-27 04-16 04-08 03-23 04-12 04-04 04-24 04-08 03-31 04-20 04-05 03-27 04-16 04-01 04-21 04-12".split())])]
righe = []
for e, dd in E.items():
    i = np.unique([G.searchsorted(d, side="right") - 1 for d in dd]); i = i[(i > 120) & (i + 26 < len(G))]
    for b, x in B.items():
        s = np.cumsum(x)
        for a in range(-15, 16, 1):
            for l in (3, 5, 7, 10):
                y = s[i + a + l] - s[i + a]; w = G[i].year <= 2009; t = lambda q: q.mean() / q.std() * np.sqrt(len(q)) if len(q) > 7 else 0; righe.append((e, len(i), b, a + 1, a + l, round(t(y), 1), round(t(y[w]), 1), round(t(y[~w]), 1), round(y.mean(), 2)))
d = pd.DataFrame(righe, columns="ev n bers da a t t1 t2 media".split()); d["k"] = np.where(np.sign(d.t1) == np.sign(d.t2), d[["t1", "t2"]].abs().min(axis=1), 0); print(len(d)); print(d.sort_values("k", ascending=False).drop_duplicates(["ev", "bers"]).head(25).to_string()); print(d.reindex(d.t.abs().sort_values(ascending=False).index).drop_duplicates(["ev", "bers"]).head(15).to_string())
