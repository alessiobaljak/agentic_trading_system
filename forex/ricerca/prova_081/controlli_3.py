"""Prova 081: il blocco mese contato per ciclo (da metà mese a metà mese) e per gamba; segno o scala; che cosa cambia fra una versione e l'altra."""
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import ricette as rc, lab
from forex.ricerca.prova_081.lab import prova, sh
CAL = rc.CAL; m, n = (x.to_numpy() for x in rc.posti()); ciclo = pd.Series((CAL + pd.Timedelta(days=16)).to_period("M"), index=CAL); p = rc.prezzi("L"); v = p[rc.EUROPA].mean(axis=1).diff().ewm(halflife=40, min_periods=40).std() * 260 ** .5; k = (rc.CALMA / v).clip(upper=1).reindex(CAL)
def conta(nome, w, ora="L"):
    x = prova(w, ora); c = x.groupby(ciclo).sum(); a = x[(m >= 0) & (m <= 2)]; s = lambda y: y.mean() / y.std(ddof=1) * 12 ** .5; print(f"{nome:42s} Sharpe giorni {sh(x):.2f} cicli {s(c):.2f} t cicli {c.mean() / c.std(ddof=1) * len(c) ** .5:.2f} senza i 5 migliori {s(c.sort_values()[:-5]):.2f} cicli vinti {(c > 0).mean() * 100:.0f}%")
conta("segno, New York", rc.blocco_mese(p, scala=1e-9, londra=False), 11); conta("segno, Londra", rc.blocco_mese(p, scala=1e-9)); conta("scala 1%", rc.blocco_mese(p)); conta("scala 1% e volatilità", rc.blocco_mese(p).mul(k, axis=0)); conta("scala 2%", rc.blocco_mese(p, scala=.02))
w = rc.blocco_mese(p).mul(k, axis=0); conta("solo prima", w.mul(((m >= 1) & (m <= 2)).astype(float), axis=0)); conta("solo dopo", w.mul((~((m >= 1) & (m <= 2))).astype(float), axis=0)); conta("solo dopo, giorno 0", w.mul((m == 0).astype(float), axis=0)); conta("solo dopo, giorni 1-3", w.mul(((n <= 3) & (m > 2)).astype(float), axis=0)); conta("solo dopo, giorni 4-5", w.mul(((n >= 4) & (n <= 5)).astype(float), axis=0))
for n_, g in (("nove", rc.NOVE), ("merci", ["AUD", "NZD", "CAD"]), ("scandinave", ["SEK", "NOK"])): conta(n_, rc.blocco_mese(p, valute=g))
