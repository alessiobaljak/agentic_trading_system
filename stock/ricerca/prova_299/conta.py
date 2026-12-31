"""Prova 299: conta soltanto i casi (prima chiusura sotto 5 $ dopo 120 sedute sopra). Nessun rendimento. Dati fino al 31/12/2024."""
import pandas as pd
from stock.ricerca.serie_complete import barre

p = barre(["col", "data", "c_r", "dollari"]).sort_values(["col", "data"])
p = p[p.data <= "2024-12-31"]
g = p.groupby("col")
p["min_prima"] = g.c_r.transform(lambda s: s.shift(1).rolling(120, min_periods=120).min())
p["dv"] = g.dollari.transform(lambda s: s.shift(1).rolling(60, min_periods=60).median())
ev = p[(p.c_r < 5) & (p.min_prima >= 5)]
for nome, soglia in (("tutti", 0), ("almeno 2 milioni al giorno", 2e6)):
    x = ev[ev.dv >= soglia]
    print(nome, len(x), dict(x.data.dt.year.value_counts().sort_index()))
