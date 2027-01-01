"""Controllo del volume scaricato: quanti giorni mostrano volumi minuscoli e quanto pesano fra i casi «con pochi scambi». Niente prezzi né rendimenti."""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/home/user/agentic_trading_system")
from forex.ricerca import dati
from forex.ricerca.prova_036 import volumi

cal = dati.calendario()
R = {c: volumi.relativo(c).reindex(cal) for c in volumi.VALUTE}
bassi = pd.DataFrame({c: d.rel < 1 for c, d in R.items()})
gruppo = bassi.sum(axis=1) >= 2
print("valuta | mediana volume 2016 e 2017-24 | quota giorni sotto 5% del 90o percentile dell'anno (2017-24) | fra i casi con pochi scambi nel gruppo: quota sotto 0,05 volte, sotto 0,25, fra 0,25 e 1")
tutti = []
for c, d in R.items():
    v = d.volume
    alto = v.groupby(v.index.year).transform(lambda x: x.quantile(0.9))
    mini = (v < 0.05 * alto)[v.index.year >= 2017]
    r = d.rel[gruppo & (d.rel < 1)]
    tutti.append(r)
    print(c, "|", int(v[v.index.year == 2016].median()), int(v[v.index.year >= 2017].median()), "|", round(float(mini.mean()), 2),
          "|", len(r), round(float((r < 0.05).mean()), 2), round(float((r < 0.25).mean()), 2), round(float((r >= 0.25).mean()), 2))
r = pd.concat(tutti)
print("tutte: casi", len(r), "sotto 0,05:", round(float((r < 0.05).mean()), 3), "sotto 0,25:", round(float((r < 0.25).mean()), 3))
v = R["EUR"].volume
mesi = (v > 20000).groupby([v.index.year, v.index.month]).mean()
print("euro, quota di giorni con volume sopra 20.000, media per mese dell'anno 2017-24:", mesi[mesi.index.get_level_values(0) >= 2017].groupby(level=1).mean().round(2).to_dict())
print("euro, massimo annuo:", v.groupby(v.index.year).max().astype(int).to_dict())
