"""Prova 376: due fatti citati nel rapporto, controllati sui dati.   python3 -m stock.ricerca.prova_376.verifica_fatti"""
from stock.ricerca.prova_376 import comune as K
import numpy as np
import pandas as pd

from stock.ricerca.dati_comuni import barre_alpaca
from stock.ricerca.prova_054 import prova as P54
from stock.ricerca.prova_089 import prova as P

print("prova 57, costo per lato nel codice:", P54.COSTO_LATO)
spy = K.spy_totale()
for f in ("SPY", "QQQ"):
    D = P.costruisci(barre_alpaca(f, "1Min", "2020-01-01", "2020-04-01")); manc = np.isnan(D.c).sum(1); t = pd.Series(manc, index=D.date)
    print(f, "marzo 2020, sedute con oltre 10 minuti mancanti:", {str(a.date()): (int(v), f"{100 * spy[a]:.1f}%") for a, v in t[t > 10].items()})
d = pd.read_csv(K.VARIANTI); e = d[d.lettura.fillna("").str.contains("prezzo esatto")]; print("righe con lo stop d'origine che passano la 2:", int((e.cond2 == "si").sum()), "su", len(e))
