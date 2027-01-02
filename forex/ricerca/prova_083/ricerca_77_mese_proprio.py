"""Ricerca 77: a fine mese conta anche quanto si e' mossa nel mese la valuta stessa? Cambi BCE 1999-2020, quattro pezzi; e rendimenti, oro e borse estere del mese nelle stesse due finestre, 2015-2020."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083 import modello as mo, ricette as rc
G = mo.lavorativi(); G = G[G <= ar.FINE]; da, fi = rc.dal_fondo(G); z, _ = mo.unita("USDDKK USDSEK USDNOK USDPLN USDZAR USDMXN USDSGD EURSEK EURNOK EURPLN EURHUF EURCZK".split(), G); z = (-z).fillna(0); z["EUROPA"] = z[["USDDKK", "USDSEK", "USDNOK", "USDPLN"]].mean(axis=1); z["SEI"] = z[rc.PAESI].mean(axis=1); z["CE/EUR"] = z[["EURPLN", "EURHUF", "EURCZK"]].mean(axis=1); z["SC/EUR"] = z[["EURSEK", "EURNOK"]].mean(axis=1); ult = np.flatnonzero(fi == -1); ult = ult[(ult > 60) & (ult + 12 < len(G))]; FI = ((-3, 0), (-1, 0), (0, 1), (0, 3), (0, 6), (1, 6), (5, 10))
for p in ("EUROPA", "SEI", "CE/EUR", "SC/EUR"):
    c = np.concatenate([[0], np.cumsum(z[p].to_numpy())]); o = {}
    for a, b in FI:
        m = np.array([c[i + a + 1] - c[i - int(da[i]) + 1] for i in ult]) / 4.5; y = np.array([c[i + b + 1] - c[i + a + 1] for i in ult]); r = np.clip(m, -2, 2) * y; an = G[ult].year; t = lambda k: round(r[k].mean() / r[k].std() * np.sqrt(k.sum()), 1); o[f"{a}..{b}"] = {"tutto": t(an > 0), **{f"{u}-{w}": t((an >= u) & (an <= w)) for u, w in ((1999, 2004), (2005, 2010), (2011, 2015), (2016, 2020))}}
    print("propria mossa del mese:", p); print(pd.DataFrame(o).T.to_string())
I = np.log(ar.indici()); R = ar.rendimenti(); f = lambda s: s.dropna()[lambda q: ~q.index.duplicated()].reindex(G, method="ffill").to_numpy()
X = {"borsa usa": f(I.USD), "borsa euro": f(I.EUR), "borsa svezia": f(I.SEK), "due anni usa": f(R.USD), "due anni euro": f(R.EUR), "borsa singapore": f(I.SGD), "borsa giappone": f(I.JPY)}
for p in ("EUROPA", "SEI"):
    c = np.concatenate([[0], np.cumsum(z[p].to_numpy())]); o = {}
    for n, x in X.items():
        q = {}
        for a, b in FI: k = np.array([i for i in ult if np.isfinite(x[i - int(da[i])]) and G[i] >= pd.Timestamp("2014-12-01")]); m = np.array([x[i + a - 1] - x[i - int(da[i])] for i in k]); m = np.clip(m / m.std(), -2, 2); y = np.array([c[i + b + 1] - c[i + a + 1] for i in k]); r = m * y; q[f"{a}..{b}"] = round(r.mean() / r.std() * np.sqrt(len(r)), 1)
        o[n] = q
    print(p); print(pd.DataFrame(o).T.to_string())
