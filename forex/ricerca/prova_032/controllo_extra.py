"""Due controlli: prezzi del 15 gennaio 2015 valuta per valuta; lire turche comprate contro e rimaste la notte (interesse più alto di 20 punti)."""
import numpy as np
import pandas as pd
import calcola as K

g = pd.Timestamp("2015-01-15")
for v, (c, s) in K.PRINCIPALE.items():
    r = K.T[c].loc[g]
    print(v, "P0", bool(r.p0 == r.p0), "P1", bool(r.p1 == r.p1), "forza %.2f%%" % (s * np.log(r.p1 / r.p0) * 100) if r.p0 == r.p0 and r.p1 == r.p1 else "")
for c in ("USDTRY", "EURTRY"):
    o = K.operazioni(K.scelte_sola(c))
    o = o[o.giorno >= "2016-01-01"]
    n = (K.giorno_di_scambio(pd.DatetimeIndex(o.uscita)) - K.giorno_di_scambio(pd.DatetimeIndex(o.entrata))).days.to_numpy()
    m = (o.lato > 0).to_numpy() & (o.notte != 0).to_numpy()
    extra = np.where(m, .20 / 360 * n, 0)
    print(c, "comprate con notte", int(m.sum()), "costo in più %.3f%%" % (extra.sum() * 100), "somma prima %.2f%% dopo %.2f%%" % (o.netto.sum() * 100, (o.netto.sum() - extra.sum()) * 100))
