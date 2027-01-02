"""Ricerca 58: fuori dai sette giorni dopo la Fed tenere una posizione piccola nel verso opposto (cosi' la scommessa media sul dollaro e' zero): conto lungo e conto esatto."""
import pandas as pd
from forex.ricerca.prova_083 import ricette as rc
from forex.ricerca.prova_083.ricerca_49_vicine import riga
B = rc.BASE; P = rc.PAESI; V = {}
for f in (0, .2, .37): V[f"1 fuori {f}"] = {**B, "fuori": f}; V[f"solo Fed sei fuori {f}"] = {**B, "sorprese": 0.0, "fuori": f}; V[f"solo Fed tre fuori {f}"] = {**rc.RICETTE[2], "fuori": f}; V[f"3 fuori {f}"] = {**rc.RICETTE[3], "fuori": f}
print(pd.DataFrame({k: riga(v) for k, v in V.items()}).T.to_string())
from forex.ricerca.prova_083.ricerca_57_ricette_prima import tabella
print(tabella(V, False))
