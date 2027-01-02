"""Ricerca 56: la ricetta con il solo motivo della Federal Reserve: paniere, peso degli interessi, ora, giorno d'uscita, rischio; conto esatto."""
import pandas as pd
from forex.ricerca.prova_083 import ricette as rc
from forex.ricerca.prova_083.ricerca_49_vicine import riga
B = {**rc.BASE, "sorprese": 0.0}; P = rc.PAESI; V = {"base": {}}
for x in (0, 2.0, 3.0, 4.0): V[f"interessi {x}"] = dict(interessi=x)
for n, c in {"SEK NOK SGD": P[:2] + P[5:], "SEK NOK SGD PLN": P[:3] + P[5:], "SEK NOK ZAR SGD": P[:2] + [P[3], P[5]], "otto": P + ["USDHUF", "USDCZK"], "SEK NOK": P[:2], "SGD": P[5:], "ZAR MXN": P[3:5]}.items(): V[n] = dict(coppie=c)
for x in ((1, 7), (1, 9), (2, 8), (1, 10)): V[f"dopo {x}"] = dict(dopo=x); V[f"SEK NOK SGD dopo {x}"] = dict(dopo=x, coppie=P[:2] + P[5:])
for h in (8, 11): V[f"ora {h}"] = dict(ora=h); V[f"SEK NOK SGD ora {h}"] = dict(ora=h, coppie=P[:2] + P[5:])
for r in (.12, .2): V[f"rischio {r}"] = dict(rischio=r)
print(pd.DataFrame({k: riga({**B, **v}) for k, v in V.items()}).T.to_string())
