"""Prova 078: riscontro contabile fra operazioni e serie, e conteggi a parte, dai soli file di questa prova."""
import numpy as np
import pandas as pd
from forex.ricerca.prova_078 import motore as M

Q = M.QUI
for v in "ABC":
    t = pd.read_csv(Q / f"operazioni_{v}.csv.gz", parse_dates=["entrata_utc", "uscita_utc"])
    s = pd.read_csv(Q / f"serie_{v}.csv", index_col=0, parse_dates=True).netto
    conto = 10000 * (1 + s).cumprod()
    prima = conto.shift(1).fillna(10000)
    n = t.peso * prima.reindex(t.entrata_utc.dt.normalize()).to_numpy()
    mesi = s.groupby([s.index.year, s.index.month])
    vivi = mesi.apply(lambda x: (x != 0).any()); su = mesi.apply(lambda x: (1 + x).prod() > 1)
    print(v, "finale serie", round(float(conto.iloc[-1]), 2), "dalle operazioni", round(float(10000 + (n * t.netto).sum()), 2),
          "mesi con posizioni", int(vivi.sum()), "in guadagno", int(su.sum()))
    sl = t[t.slittata == 1]
    if len(sl): print("  slittate", sorted(set(sl.uscita_utc.dt.strftime("%Y-%m-%d"))))
    if v == "C":
        fuori = (t.entrata_utc < "2020-03-28") & (t.entrata_utc >= "2020-02-20") & t.uscita_utc.dt.strftime("%m-%d").isin(["03-12", "03-13", "03-18", "03-26"]) & t.banca.isin(["USD", "GBP", "AUD", "CAD"])
        x = t[fuori]
        print("  marzo 2020 per banca e uscita", (x.peso * x.netto * 100).groupby([x.banca, x.uscita_utc.dt.strftime("%m-%d")]).sum().round(3).to_dict())
c = pd.read_csv(M.DATI / "casi_A.csv")
print("A 2020", c[c.D.str.startswith("2020")][["valuta", "D", "verso"]].values.tolist())
