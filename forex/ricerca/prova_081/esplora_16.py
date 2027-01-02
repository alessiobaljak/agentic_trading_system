"""Prova 081, sedicesimo giro: le manopole del ciclo del mese una alla volta (finestre, scala, gruppo, ora, borsa usata, miscela)."""
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import lab, segnali as sg
from forex.ricerca.prova_081.lab import G10, CAL, riga, tabella
from forex.ricerca.prova_081.mese import punteggi
E3, E5 = ["EUR", "GBP", "CHF"], ["EUR", "GBP", "CHF", "SEK", "NOK"]; R = []
def fai(n, c=E3, ora=11, quale="due", **k):
    a, b = punteggi(ora, **k); s = {"due": a + b, "prima": a, "dopo": b}[quale]; r = riga(n, pd.DataFrame({v: s / len(c) for v in c}), ora); R.append(r)
fai("base"); fai("base prima", quale="prima"); fai("base dopo", quale="dopo")
for s in (0, .005, .02, .03): fai(f"scala borsa {s}", sb=s)
for s in (0, .005, .02, .03): fai(f"scala dollaro {s}", sd=s)
for p in ((-4, 0), (-3, 0), (-1, 0), (-2, -1)): fai(f"prima {p}", prima=p)
for p in ((0, 2), (0, 3), (0, 4), (0, 5), (0, 7), (0, 8), (0, 10), (1, 5), (1, 6), (2, 6)): fai(f"dopo {p}", dopo=p)
for m in (0, .25, .75, 1): fai(f"miscela borsa {m}", mix=m)
for n, c in (("e5", E5), ("g10", G10), ("e8", E3 + ["PLN", "HUF", "CZK"]), ("eur", ["EUR"]), ("gbp", ["GBP"]), ("chf", ["CHF"]), ("yen", ["JPY"]), ("merci", ["AUD", "NZD", "CAD"])): fai(f"gruppo {n}", c)
for o in (3, 5, 7, 9, 12, 13, 15, 16): fai(f"ora {o}", ora=o)
b = sg.borse(); fai("borsa USA di ieri", borsa=b["USD"]); fai("borsa media quattro", borsa=b[["USD", "EUR", "GBP", "JPY"]].ffill().mean(axis=1)); fai("borsa europea", borsa=b["EUR"])
print(tabella(R))
