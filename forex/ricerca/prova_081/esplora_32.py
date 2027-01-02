"""Prova 081, trentaduesimo giro: il ciclo del mese con la leva secondo la volatilità, memorie e bersagli diversi, nel conto vero."""
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import ricette as rc
from forex.ricerca.prova_081.conto import conto, riassunto
from forex.ricerca.prova_081.coppie_giuste import scegli
p = rc.prezzi("L"); w0 = rc.blocco_mese(p); g = p[rc.EUROPA].mean(axis=1).diff(); R = []
print("volatilità annua del gruppo 2016-2020, quantili:", (g.ewm(halflife=20, min_periods=40).std() * 260 ** .5).reindex(rc.CAL).quantile([.1, .25, .5, .75, .9, .99]).round(3).to_dict())
def una(nome, w):
    s, d, G = conto(scegli(w, tetto=4.8, minima=.03), "L", dettagli=True, tetto=4.8, minimo=1000); r = riassunto(s); R.append({"nome": nome, **{x: r[x] * 100 if x not in ("sharpe", "t", "mesi") else r[x] for x in r}, "peggior giorno": s.min() * 100, "leva attiva": d.leva_apertura[d.leva_apertura > .5].mean()})
una("ferma 4.8", w0 * 4.8); una("ferma 4", w0 * 4)
for h in (10, 20, 40, 80):
    v = (g.ewm(halflife=h, min_periods=40).std() * 260 ** .5).reindex(rc.CAL)
    for bers in (.06, .07, .08): una(f"memoria {h} bersaglio {bers}", w0.mul((bers / v).clip(upper=1), axis=0) * 4.8)
v = (g.ewm(halflife=20, min_periods=40).std() * 260 ** .5).reindex(rc.CAL)
for t in (.25, .30, .35, .40): una(f"rischio {t} tetto 4.8", w0.mul((t / v).clip(upper=4.8), axis=0))
print(pd.DataFrame(R).set_index("nome").round(2).to_string())
