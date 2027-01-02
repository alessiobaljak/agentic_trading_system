"""Prova 51: legame al minuto fra indice e una coppia (primo argomento) ai ritardi da -8 a +8 minuti e a +-60, anno per anno (solo controllo dell'orologio, ore 9-16 di New York).
Uso: PYTHONPATH=. python3 forex/ricerca/prova_051/orologio.py"""
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati
from forex.ricerca.prova_051.scarica_indice import minuti_indice

import sys
coppia = sys.argv[1] if len(sys.argv) > 1 else "USDJPY"
j = dati.minuti(coppia, range(2016, 2025))
righe = {}
for a in range(2016, 2025):
    i = minuti_indice(a).c.astype(float)
    y = j.c[j.index.year == a]
    ny = i.index.tz_localize("UTC").tz_convert("America/New_York")
    ri = np.log(i).diff()[i.index.to_series().diff() == pd.Timedelta("1min")]
    ri = ri[pd.Series((ny.hour >= 9) & (ny.hour < 16) & (ny.dayofweek < 5), index=i.index).reindex(ri.index).values]
    ry = np.log(y).diff()[y.index.to_series().diff() == pd.Timedelta("1min")]
    righe[a] = {k: ri.corr(ry.shift(k, freq="min")) for k in [-60, *range(-8, 9), 60]}
t = pd.DataFrame(righe).T
t.to_csv(Path(__file__).with_name(f"controllo_orologio_{coppia}.csv"), float_format="%.3f")
print(t[[-60, -6, -5, -4, -2, -1, 0, 1, 2, 5, 60]].round(2).to_string())
