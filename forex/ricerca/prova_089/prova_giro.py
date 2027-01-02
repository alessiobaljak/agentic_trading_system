"""Prima prova di segnali.py: tempi, memoria e quanto sono accesi i segnali. Nessun guadagno."""
import resource
import time

import numpy as np
import pandas as pd

from forex.ricerca.prova_089 import comune as C, comune_prova as P, segnali as S

t0 = time.time()
print(P.spente())
serie = S.serie_della_prova()
t1 = time.time()
print("dati", round(t1 - t0))
c, ex, W, mese, F, v = P.giro(serie)
print("giro", round(time.time() - t1), "GB", resource.getrusage(0).ru_maxrss / 1e6)
g = c["g"]
x = c["S"][g >= "2016-01-01"][:, :, :12]
print("accesi", np.round((x != 0).mean((0, 1, 2)), 3))
print("media dove acceso", [round(float(np.abs(x[..., j][x[..., j] != 0]).mean()), 2) for j in range(16)])
j = C.VALUTE.index("JPY")
cr = pd.Series((c["S"][:, :, j, 11] != 0).any(1), index=g)
print("crolli", cr.groupby(g.year).sum().to_dict())
print("valide per anno", pd.Series(v[:, :, :12].mean((1, 2)), index=g).groupby(g.year).mean().round(3).to_dict())
