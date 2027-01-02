"""Ricerca 62: quanto rischio sta dentro la discesa del 30%: conto esatto 2016-2020 e conto lungo 2000-2015, ricette 1 e 3."""
import pandas as pd
from forex.ricerca.prova_083 import ricette as rc
from forex.ricerca.prova_083.ricerca_49_vicine import riga
from forex.ricerca.prova_083.ricerca_57_ricette_prima import prima
o = {}
for N in (1, 3):
    for r in (.15, .175, .2, .225, .25):
        C = {**rc.RICETTE[N], "rischio": r}; x = riga(C); n = prima(C)
        for a, b in (("2000", "2007"), ("2008", "2015")): k = (1 + n[a:b]).cumprod(); x[f"discesa {a[2:]}-{b[2:]}"] = round((k / k.cummax() - 1).min() * 100, 1); x[f"medio {a[2:]}-{b[2:]}"] = round(n[a:b].mean() * 26000, 1)
        o[f"ricetta {N} rischio {r}"] = x
print(pd.DataFrame(o).T.to_string())
