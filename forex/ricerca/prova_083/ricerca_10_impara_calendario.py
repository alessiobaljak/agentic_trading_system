"""Ricerca 10: il profilo medio dentro il mese e il mese dell'anno imparati solo dagli anni prima (cambi BCE dal 1999), provati anno per anno; Sharpe del prezzo prima delle spese."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca import anni_di_ricerca as ar
b = ar.cambi_bce().ffill(); l = -np.log(b); l["EUR"] = 0.0
cop = "SEK/EUR NOK/EUR PLN/EUR HUF/EUR CZK/EUR TRY/USD ZAR/USD MXN/USD SGD/USD SEK/USD NOK/USD PLN/USD HUF/USD CZK/USD ZAR/AUD MXN/CAD NOK/SEK PLN/HUF HUF/CZK EUR/USD AUD/USD JPY/USD GBP/USD CAD/USD NZD/USD CHF/USD AUD/EUR JPY/EUR GBP/EUR CAD/EUR NZD/EUR CHF/EUR".split()
P = pd.DataFrame({c: l[c[:3]] - l[c[4:]] for c in cop}); r = P.diff().clip(-.03, .03); v = np.sqrt((r ** 2).ewm(span=120, min_periods=60).mean()).shift(1).clip(lower=.0008); z = (r / v).clip(-4, 4); g = r.index
s = pd.Series(1, g); m = [g.year, g.month]; da = s.groupby(m).cumsum(); fi = da - s.groupby(m).transform("sum") - 1; pos = np.where(fi >= -11, fi, np.minimum(da, 11) ) ; pos = np.where(pos < 0, pos + 11, pos + 10)          # 0..21 in cerchio
def impara(chiave, n, liscia, rit=False):
    """t medio per casella, solo anni prima; media ritirata; liscia = caselle vicine unite."""
    W = pd.DataFrame(0.0, g, cop)
    for y in range(2004, ar.FINE.year + 1):
        k = (g.year < y) & (g.year >= 1999); x = z[k]; x = x - x.mean(); q = chiave[k]; mu = np.full((n, len(cop)), 0.0)
        for j in range(n):
            vic = [(j + d) % n for d in range(-liscia, liscia + 1)]; e = x[np.isin(q, vic)]; mu[j] = (e.mean() * np.sqrt(e.count())).fillna(0).where(e.count() > 60 * (2 * liscia + 1), 0)
        t = g.year == y; W.loc[t] = mu[chiave[t]]
    return W
def sh(x): return x.mean() / (x.std() + 1e-12) * 16.12
K = {"dentro_mese0": impara(pos, 22, 0), "dentro_mese1": impara(pos, 22, 1), "dentro_mese2": impara(pos, 22, 2), "mese_anno": impara(g.month.to_numpy() - 1, 12, 0), "settimana": impara(g.dayofweek.to_numpy(), 5, 0)}
for n, W in K.items():
    pn = (W.clip(-3, 3) * z); o = pd.DataFrame({u: pn[c:d].apply(sh) for u, c, d in (("04-07", "2004", "2007"), ("08-15", "2008", "2015"), ("16-20", "2016", "2020"))}).T.round(2)
    gr = {"tutte": cop, "nove": cop[:9], "CE": cop[2:5], "EM": cop[5:8], "G10usd": cop[19:26]}; 
    for k, c in gr.items(): x = pn[c].mean(axis=1); o[k] = [round(sh(x[a:b]), 2) for a, b in (("2004", "2007"), ("2008", "2015"), ("2016", "2020"))]
    print(n); print(o.T.T.to_string())
    a = pn[cop[:9]].mean(axis=1); print("  nove per anno:", a.groupby(a.index.year).apply(sh).round(1).loc[2004:].to_dict())
