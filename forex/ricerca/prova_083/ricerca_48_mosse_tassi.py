"""Ricerca 48: dopo una mossa della banca centrale di casa (2016-2020) la valuta prosegue? Rendimento col segno della mossa; poi il ciclo dei tassi (variazione a 3, 6, 12 mesi) come segnale per valuta."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca.prova_083.comune import *
L = lab(9); g = L.g[L.g >= "2016-01-04"]; T = L.T.reindex(g); v = volat(L); P = {"SEK": "EURSEK", "NOK": "EURNOK", "PLN": "EURPLN", "HUF": "EURHUF", "CZK": "EURCZK", "TRY": "USDTRY", "ZAR": "USDZAR", "MXN": "USDMXN"}
F = pd.DataFrame({c: (-L.F[p] / v[p]).reindex(g).clip(-8, 8) for c, p in P.items()}).fillna(0); cs = F.cumsum(); ev = []
for c in P:
    d = T[c].diff(); d = d.where(d.abs() > .0009, 0); i = np.flatnonzero(d.to_numpy() != 0)
    for k in i: ev.append((c, g[k], np.sign(d.iloc[k]), *[(cs[c].iloc[min(k + h, len(g) - 1)] - cs[c].iloc[k]) for h in (3, 5, 10, 20, 60)]))
e = pd.DataFrame(ev, columns="c d s h3 h5 h10 h20 h60".split()); print(len(e), e.groupby(["c", "s"]).size().unstack().to_string())
for n, x in {"tutte": e, "senza TRY": e[e.c != "TRY"], "rialzi": e[e.s > 0], "tagli": e[e.s < 0], "TRY": e[e.c == "TRY"], "ZAR MXN": e[e.c.isin(["ZAR", "MXN"])], "CE": e[e.c.isin(["PLN", "HUF", "CZK"])]}.items(): print(n, {h: (round((x[h] * x.s).mean(), 2), round((x[h] * x.s).mean() / (x[h] * x.s).std() * np.sqrt(len(x)), 1)) for h in ("h3", "h5", "h10", "h20", "h60")})
def sh(x): return round(x.mean() / (x.std() + 1e-12) * 16.12, 2)
for k in (60, 125, 250):
    for rel in (0, 1):
        D = pd.DataFrame({c: T[c] - T[c].shift(k) - ((T["EUR" if P[c][:3] == "EUR" else "USD"] - T["EUR" if P[c][:3] == "EUR" else "USD"].shift(k)) if rel else 0) for c in P}); D = D.div(D.expanding(100).std() + 1e-4).clip(-2, 2); p = D * F; print(k, "relativo" if rel else "da solo", p.apply(sh).to_dict(), "insieme", sh(p.mean(axis=1)), {y: sh(p.mean(axis=1)[str(y)]) for y in range(2016, 2021)})
