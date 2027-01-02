"""Ricerca 64: dopo un balzo di un giorno del paniere contro dollaro (in su o in giu') che cosa succede nei giorni dopo, fuori dai giorni della Fed, 1999-2020 in quattro pezzi."""
import numpy as np, pandas as pd
from forex.ricerca.prova_083 import modello as mo
from forex.ricerca.prova_083.ricerca_57_ricette_prima import FED
G = mo.lavorativi(); z, _ = mo.unita("USDSEK USDNOK USDPLN USDZAR USDSGD USDMXN".split(), G); b = -z.mean(axis=1); b = b / b.rolling(250, min_periods=60).std().shift(1); x = b.fillna(0).to_numpy(); g = z.index; f = np.zeros(len(x), bool)
for k in g.searchsorted(FED[FED <= g[-1]]): f[k:k + 9] = True
cs = np.concatenate([[0], np.cumsum(x)]); r = []
for k in (1, 2, 3, 5):
    m = np.array([cs[i + 1] - cs[max(0, i + 1 - k)] for i in range(len(x))]) / np.sqrt(k)
    for so in (1.0, 1.5, 2.0):
        for verso in (1, -1):
            for h in (3, 5, 10, 20):
                e, u = [], -99
                for i in np.flatnonzero(verso * m > so):
                    if i > 300 and i - u >= h and i + 2 + h < len(x) and not f[i]: e.append(i); u = i
                e = np.array(e); y = cs[e + 2 + h] - cs[e + 2]; a = g[e].year; t = lambda v: round(v.mean() / v.std() * np.sqrt(len(v)), 1) if len(v) > 8 else 0; r.append((k, so, "su" if verso > 0 else "giu", h, len(e), round(y.mean(), 2), t(y), *[t(y[(a >= p) & (a <= q)]) for p, q in ((1999, 2004), (2005, 2010), (2011, 2015), (2016, 2020))]))
d = pd.DataFrame(r, columns="giorni soglia verso tenuta n media t t1 t2 t3 t4".split()); print(d.reindex(d.t.abs().sort_values(ascending=False).index).head(20).to_string())
