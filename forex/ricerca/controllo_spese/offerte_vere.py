"""La differenza fra acquisto e vendita della tabella comune contro quella misurata su ogni cambio di offerta di Dukascopy (`forex/ricerca/offerte.py`), ora per ora e anno per anno.
Scrive `offerte_vere.csv`: mercato, anno, ora di New York, differenza misurata e differenza della tabella (senza commissione), in punti base del prezzo.
    PYTHONPATH=. python3 -m forex.ricerca.controllo_spese.offerte_vere"""
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import offerte, spese

righe = []
for c in ("EURUSD", "GBPUSD", "USDJPY"):
    for a in range(2016, 2021):
        if not (offerte.DOVE / f"{c}_{a}.parquet").exists(): continue
        x = offerte.minuti(c, [a]); h = x.index.tz_localize("UTC").tz_convert("America/New_York").hour
        t = pd.Series(np.asarray(spese.differenza(c, x.index)) - spese.RICARICO, x.index)
        for o in range(24): righe.append((c, a, o, round(x.dm[h == o].mean() * 1e4, 3), round(t[h == o].mean() * 1e4, 3)))
d = pd.DataFrame(righe, columns="mercato anno ora misurata tabella".split()); d.to_csv(Path(__file__).with_suffix(".csv"), index=False)
g = d[~d.ora.isin([16, 17, 18])].groupby(["mercato", "anno"])[["misurata", "tabella"]].mean(); g["rapporto"] = g.tabella / g.misurata; print(g.round(2).to_string())
n = d[d.ora.isin([17])].groupby("mercato")[["misurata", "tabella"]].mean(); print("ore 17 di New York\n", n.round(2).to_string())
