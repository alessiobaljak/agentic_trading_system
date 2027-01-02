"""Ricerca 76: il ritorno dopo la fine del mese sul conto esatto: da solo (giorno d'uscita, paniere, grandezza) e insieme agli altri motivi; paniere delle coperture."""
import pandas as pd
from forex.ricerca.prova_083 import ricette as rc
from forex.ricerca.prova_083.ricerca_49_vicine import riga
B = rc.BASE; P = rc.PAESI; E = rc.EUROPA; T = rc.TUTTE; zero = dict(fed=0.0, sorprese=0.0, fuori=0.0, coperture=0.0, coppie=E, paniere=E); o = {}
for f in (4, 5, 6, 7, 8, 9, 10): o[f"solo E fino al {f}"] = riga({**B, **zero, "ritorno": 1.5, "ritorno_a": (-1, f)})
for n, e in {"danese": E[:1], "DKK SEK NOK": E[:3], "Europa e SGD": E + ["USDSGD"], "Europa fiorino ceca": E + ["USDHUF", "USDCZK"]}.items(): o[f"solo E {n}"] = riga({**B, **zero, "ritorno": 1.5, "ritorno_a": (-1, 6), "coppie": e, "paniere": e, "europa": e})
for f in (5, 6, 7): o[f"solo D ed E fino al {f}"] = riga({**B, **zero, "coperture": 1.5, "ritorno": 1.5, "ritorno_a": (-1, f)})
for N in (1, 2, 3):
    for x in (0, 1.0, 1.5):
        for f in (5, 6, 7): o[f"ricetta {N} + E {x} fino al {f}"] = riga({**rc.RICETTE[N], "ritorno": x, "ritorno_a": (-1, f)})
print(pd.DataFrame(o).T.to_string())
