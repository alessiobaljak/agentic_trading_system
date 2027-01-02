"""Prova 081, trentesimo giro: ora di Londra contro ora di New York, giorni lavorativi di Londra o no, finestre e gruppi, dal programma delle ricette."""
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import ricette as rc
from forex.ricerca.prova_081.lab import riga, tabella
R = []; p = None
def fai(n, ora="L", **k): R.append(riga(n, rc.blocco_mese(rc.prezzi(ora).reindex(rc.CAL) if k.get("peso_dollaro") else p, **k), ora))
fai("New York, calendario semplice", 11, londra=False); fai("New York, giorni di Londra", 11); fai("Londra, calendario semplice", londra=False); fai("Londra, giorni di Londra")
for k in ({"dopo": 2}, {"dopo": 3}, {"dopo": 4}, {"dopo": 6}, {"dopo": 7}, {"prima": 1}, {"prima": 3}, {"scala": .005}, {"scala": .02}, {"scala": .03}, {"dopo": 0}, {"peso_dollaro": .5}, {"peso_dollaro": 1.0}): fai(str(k), **k)
for n, g in (("euro e sterlina", ["EUR", "GBP"]), ("cinque", rc.EUROPA + ["SEK", "NOK"]), ("nove", rc.NOVE)): fai(n, valute=g)
print(tabella(R)); m, n = rc.posti(); print("ultimi giorni di Londra diversi dall'ultimo feriale:", [str(d.date()) for d in rc.CAL[(m == 0).to_numpy() & ~rc.feste_di_londra(rc.CAL)] if (d + pd.offsets.BDay(1)).month == d.month])
