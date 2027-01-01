import numpy as np, pandas as pd
from forex.ricerca.prova_006 import motore as m
N = m.notti()
for c in ["EURUSD", "GBPCHF"]:
    s, P = m.escursioni(c, N)
    x = pd.DataFrame(dict(g=[n[0] for n in N], p=[p is None for p, _, _ in P], s=np.isnan(s)))
    x["a"] = x.g.dt.year
    print(c, "\nsenza P0 per anno", x.groupby("a").p.sum().to_dict(), "\nper giorno (0=lun,6=dom)", x[x.p].g.dt.dayofweek.value_counts().to_dict(), "\nsenza s", x.groupby("a").s.sum().to_dict())
    print([str(d.date()) for d in x[x.p & (x.a == 2018)].g])
    i = np.where(x.p & (x.a == 2018))[0][0]; ts = m.carica(c)[0]; _, a, b = P[i]; print(N[i][1], ts[a-2:a+2])
