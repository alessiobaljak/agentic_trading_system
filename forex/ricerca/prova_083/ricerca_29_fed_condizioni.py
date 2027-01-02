"""Ricerca 29: quando e' piu' forte il dollaro dopo la Federal Reserve (1999-2020): salita prima della riunione, reazione del giorno, volatilita', tendenza, sorprese."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083 import modello as mo, sorprese as so
from forex.ricerca.prova_083.ricerca_24_fed_prima import D
c = ar.calendario_economico(); dopo = sorted(set(c[(c.Currency == "USD") & c.Event.str.contains("^Federal Funds Rate", regex=True)].giorno)); G = mo.lavorativi(); G = G[G <= ar.FINE]
COP = "USDSEK USDNOK USDPLN USDZAR USDSGD USDMXN".split(); z, v = mo.unita(COP); z = -z; b = z.mean(axis=1); b = b / b.rolling(250, min_periods=60).std(); x = b.to_numpy(); cs = np.nancumsum(np.nan_to_num(x)); i = G.searchsorted(pd.DatetimeIndex([pd.Timestamp(d) for d in D] + dopo)); i = i[(i > 300) & (i + 9 < len(G))]
E = so.eventi(); Gg = G[G >= "2007-01-01"]; f = so.per_giorno(E, Gg, (E.Currency != "USD") & (E.tipo == "cresc")).ewm(halflife=60).sum(); f = (f / f.rolling(750, min_periods=200).std()).reindex(G); vv = v[COP].mean(axis=1); vz = (np.log(vv) - np.log(vv).rolling(750, min_periods=250).mean()).to_numpy()
T = pd.DataFrame({"anno": G[i].year, "y": cs[i + 8] - cs[i + 1], "prima5": cs[i] - cs[i - 5], "prima10": cs[i] - cs[i - 10], "prima20": cs[i] - cs[i - 20], "giorno1": cs[i + 1] - cs[i], "tend60": cs[i] - cs[i - 60], "tend250": cs[i] - cs[i - 250], "vol": vz[i], "sorprese": f.to_numpy()[i]})
print("tutte", len(T), round(T.y.mean(), 2), round(T.y.mean() / T.y.std() * np.sqrt(len(T)), 1)); print(T.groupby(pd.cut(T.anno, [1998, 2002, 2006, 2011, 2015, 2020])).y.agg(["mean", "count"]).round(2).T.to_string())
for k in T.columns[2:]:
    for nome, t in {"99-10": T[T.anno <= 2010], "11-20": T[T.anno > 2010]}.items():
        t = t.dropna(subset=[k]); q = pd.qcut(t[k], 3, labels=["basso", "medio", "alto"]); a = t.groupby(q, observed=True).y.agg(["mean", "std", "count"]); print(k, nome, {n: (round(r["mean"], 2), round(r["mean"] / r["std"] * np.sqrt(r["count"]), 1)) for n, r in a.iterrows()}, "corr", round(t[k].corr(t.y), 2))
mm = T.groupby(G[i].month).y.agg(["mean", "count"]).round(2).T; print(mm.to_string()); al = i + 1; print("media per giorno 1..20", [round(np.mean(x[i[i + 20 < len(G)] + j]), 2) for j in range(-5, 21)])
