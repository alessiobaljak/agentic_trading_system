"""Ricerca 31: il rand dentro il mese, giorno per giorno, contro piu' valute e per pezzi; cumulato in unita' di volatilita'."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083 import modello as mo
G = mo.lavorativi(); cas = mo.casella(G); COP = "USDZAR AUDUSD USDCAD EURUSD USDMXN USDTRY NZDUSD".split(); z, v = mo.unita(COP, G); g = z.index; l = mo.cambi(G); cas = cas[:len(g)]
X = {"ZAR/USD": l.ZAR - l.USD, "ZAR/AUD": l.ZAR - l.AUD, "ZAR/CAD": l.ZAR - l.CAD, "ZAR/EUR": l.ZAR - l.EUR, "ZAR/panier": l.ZAR - (l.AUD + l.CAD + l.EUR + l.NZD) / 4, "ZAR/MXN": l.ZAR - l.MXN, "ZAR/TRY": l.ZAR - l.TRY, "ZAR/HUF": l.ZAR - l.HUF}
R = pd.DataFrame(X).diff().clip(-.05, .05) * 1e4; pz = {"99-04": (1999, 2004), "05-09": (2005, 2009), "10-13": (2010, 2013), "14-17": (2014, 2017), "18-20": (2018, 2020)}; nomi = [str(k - 11) if k < 11 else "+" + str(k - 10) for k in range(22)]
for n in ("ZAR/USD", "ZAR/AUD", "ZAR/panier", "ZAR/EUR", "ZAR/MXN"):
    o = {}
    for p, (a, b) in pz.items(): q = (g.year >= a) & (g.year <= b); m = R[n][q].groupby(cas[q]).mean(); o[p] = (m).round(0).reindex(range(22)).to_numpy()
    q = g.year >= 1999; y = R[n][q].groupby(cas[q]); o["t 99-20"] = (y.mean() / y.std() * np.sqrt(y.count())).round(1).to_numpy(); q = g.year >= 2013; y = R[n][q].groupby(cas[q]); o["t 13-20"] = (y.mean() / y.std() * np.sqrt(y.count())).round(1).to_numpy()
    print(n); print(pd.DataFrame(o, index=nomi).T.to_string())
