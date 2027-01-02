"""Ricerca 67: pesare meno le riunioni di fine trimestre: ricette 1 e 2, conto lungo e conto esatto."""
import pandas as pd
from forex.ricerca.prova_083 import ricette as rc
vera, vg = rc.dopo_fed, rc.lavorativi
def con(w, f0): return lambda g, dopo: (lambda s: s.where(~s.index.month.isin([3, 6, 9, 12]) | (s == 0) | (s.index.day < 11), s * w))(f0(g, dopo))      # le finestre di marzo, giugno, settembre e dicembre cominciano dopo il 13
from forex.ricerca.prova_083.ricerca_49_vicine import riga
o = {}
for N in (1, 2, 3):
    for w in (1.0, .75, .5, .25): rc.dopo_fed = con(w, vera); o[f"ricetta {N} trimestre x{w}"] = riga(rc.RICETTE[N])
print(pd.DataFrame(o).T.to_string())
from forex.ricerca.prova_083 import ricerca_57_ricette_prima as p57
f1 = rc.dopo_fed if rc.dopo_fed is p57.fed else p57.fed
for w in (1.0, .75, .5, .25): rc.dopo_fed = con(w, f1); print(w); print(p57.tabella({k: rc.RICETTE[k] for k in (1, 2)}, False))
