"""Ricerca 50: il paniere delle sei valute contro dollaro dentro il mese e attorno agli appuntamenti, tolti i giorni dopo la Fed; finestre con lo stesso segno in quattro pezzi dal 1999."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083 import modello as mo
from forex.ricerca.prova_083.ricerca_24_fed_prima import D
G = mo.lavorativi(); G = G[G <= ar.FINE]; c = ar.calendario_economico(); fed = pd.DatetimeIndex([pd.Timestamp(d) for d in D] + sorted(set(c[(c.Currency == "USD") & c.Event.str.contains("^Federal Funds Rate", regex=True)].giorno))); P6 = "USDSEK USDNOK USDPLN USDZAR USDSGD USDMXN".split(); z, _ = mo.unita(P6); b = (-z).mean(axis=1); b = b - b.rolling(500, min_periods=100).mean().shift(1); x = (b / b.rolling(250, min_periods=60).std()).fillna(0)
m = np.zeros(len(G), bool)
for k in G.searchsorted(fed): m[k + 2:k + 9] = True
xs = x.where(~m, 0.0).to_numpy(); xx = x.to_numpy(); s = pd.Series(1, G); q = [G.year, G.month]; da = s.groupby(q).cumsum(); ini = np.flatnonzero((da == 1).to_numpy()); ini = ini[(ini > 120) & (ini + 25 < len(G))]; an = G[ini].year; pz = [(1999, 2004), (2005, 2010), (2011, 2015), (2016, 2020)]; r = []
for nome, y in {"tutto": xx, "senza dopo-Fed": xs}.items():
    cs = np.concatenate([[0], np.cumsum(y)])
    for a in range(-12, 14):
        for l in (3, 5, 8):
            v = cs[ini + a + l] - cs[ini + a]; t = lambda w: w.mean() / w.std() * np.sqrt(len(w)); tt = [round(t(v[(an >= u) & (an <= w)]), 1) for u, w in pz]; r.append((nome, a + 1, a + l, round(t(v), 1), *tt, round(v.mean(), 2)))
d = pd.DataFrame(r, columns="cosa da a t t1 t2 t3 t4 media".split()); d["segni"] = np.abs(np.sign(d[["t1", "t2", "t3", "t4"]]).sum(axis=1)); print(d.reindex(d.t.abs().sort_values(ascending=False).index).head(16).to_string()); print(d[d.segni == 4].reindex(d[d.segni == 4].t.abs().sort_values(ascending=False).index).head(12).to_string())
# settimana della Fed, il resto del tempo
print("media giornaliera: dopo Fed", xx[m].mean().round(3), "resto", xx[~m].mean().round(3)); gs = pd.Series(xx, G)[~m]; print("giorno settimana fuori dalla finestra", (gs.groupby(gs.index.dayofweek).mean() / gs.groupby(gs.index.dayofweek).std() * np.sqrt(gs.groupby(gs.index.dayofweek).count())).round(1).to_dict())
