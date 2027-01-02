"""Ricerca 53: pesi dei tre motivi sul conto esatto 2016-2020."""
import pandas as pd
from forex.ricerca.prova_083 import ricette as rc
from forex.ricerca.prova_083.ricerca_49_vicine import riga
B = rc.BASE; V = {"due motivi": {}}
for f in (.25, .5, .75, 1.0): V[f"fondi {f}"] = dict(fondi=f)
for f in (.35, .5, .75): V[f"sorprese.5 fondi {f}"] = dict(fondi=f, sorprese=.5)
for f in (.35, .5): V[f"sorprese.25 fondi {f}"] = dict(fondi=f, sorprese=.25)
V["solo sorprese e fondi"] = dict(fed=0, sorprese=1.0, fondi=1.0); V["solo fondi"] = dict(fed=0, sorprese=0, fondi=1.0); V["fed e fondi"] = dict(sorprese=0, fondi=.5)
for k in ((2, 4), (4, 8, 13), (1, 2, 4), (4,), (13,)): V[f"fondi .5 settimane {k}"] = dict(fondi=.5, settimane=k)
print(pd.DataFrame({k: riga({**B, **v}) for k, v in V.items()}).T.to_string())
