"""Prova 081, ventiseiesimo giro: il ciclo del mese con la sola borsa (prima a favore, dopo contro), dal programma delle ricette: finestre, scale, gruppi, ore, e gambe separate."""
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import ricette as rc
from forex.ricerca.prova_081.lab import riga, tabella
R = []; E8 = rc.EUROPA + ["SEK", "NOK"]; pr = {}
def fai(n, ora=11, **k):
    p = pr.setdefault(ora, rc.prezzi(ora)); k = {"londra": False, **k}; k["peso_dollaro"] = 1 - k.pop("peso_borsa", 1.0); k["scala"] = k.pop("scala_borsa", .01); R.append(riga(n, rc.blocco_mese(p.reindex(rc.CAL.union(p.index)).ffill(), **k), ora))
fai("sola borsa"); fai("solo prima", dopo=0, prima=2) ; fai("mista", peso_borsa=.5); fai("solo dollaro dopo", peso_borsa=0.0)
for s in (1e-9, .005, .02, .03): fai(f"scala {s:.3f}", scala_borsa=s)
for a in (1, 3, 4): fai(f"prima {a}", prima=a)
for b in (0, 1, 2, 3, 4, 6, 7, 8, 10): fai(f"dopo {b}", dopo=b)
for n, g in (("cinque europee", E8), ("nove", rc.NOVE), ("euro", ["EUR"]), ("sterlina", ["GBP"]), ("franco", ["CHF"]), ("yen", ["JPY"]), ("merci", ["AUD", "NZD", "CAD"]), ("scandinave", ["SEK", "NOK"])): fai(f"gruppo {n}", valute=g)
for o in (3, 5, 7, 9, 12, 13, 15): fai(f"ora {o}", ora=o)
print(tabella(R))
