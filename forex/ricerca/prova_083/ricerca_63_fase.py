"""Ricerca 63: il giorno da cui si comincia a contare ogni cinque giorni di scambio non deve contare: cinque partenze diverse, tre ricette."""
import pandas as pd
from forex.ricerca.prova_083 import ricette as rc
from forex.ricerca.prova_083.ricerca_49_vicine import riga
vera = rc.lavorativi; o = {}
for N, C in rc.RICETTE.items():
    if not C["sorprese"]: continue
    for k, a in enumerate(("2006-01-02", "2006-01-03", "2006-01-04", "2006-01-05", "2006-01-06")): rc.lavorativi = lambda x=a: vera(x); o[f"ricetta {N} partenza {k}"] = riga(C)
print(pd.DataFrame(o).T.to_string())
