"""Ricerca 72: le coperture di fine mese sul conto esatto, da sole e insieme alla ricetta 1; finestre, panieri, peso."""
import pandas as pd
from forex.ricerca.prova_083 import ricette as rc
from forex.ricerca.prova_083.ricerca_49_vicine import riga
B = rc.BASE; P = rc.PAESI; E = rc.EUROPA; tutte = P + ["USDDKK"]; zero = dict(fed=0.0, sorprese=0.0, fuori=0.0); o = {"ricetta 1 di prima": riga(B)}
for x in (1.0, 2.0): o[f"solo D {x}"] = riga({**B, **zero, "coperture": x, "coppie": E})
for f in ((-5, -1), (-3, -1), (-4, 1), (-6, -1)): o[f"solo D {f}"] = riga({**B, **zero, "coperture": 1.5, "coppie": E, "finestra": f})
for n, e in {"DKK": ["USDDKK"], "DKK SEK NOK": E[:3], "con fiorino e ceca": E + ["USDHUF", "USDCZK"], "sei di A": P}.items(): o[f"solo D {n}"] = riga({**B, **zero, "coperture": 1.5, "coppie": e, "europa": e})
for x in (.75, 1.0, 1.5, 2.0): o[f"ricetta 1 + D {x}"] = riga({**B, "coperture": x, "coppie": tutte})
o["ricetta 1 con corona danese"] = riga({**B, "coppie": tutte, "paniere": tutte}); o["danese + D 1.5"] = riga({**B, "coppie": tutte, "paniere": tutte, "coperture": 1.5})
print(pd.DataFrame(o).T.to_string())
