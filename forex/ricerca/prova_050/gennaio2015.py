"""Prova 50: il 15 gennaio 2015 a parte (spese di gennaio 2016), gruppo delle 28, una coppia alla volta.
Uso: PYTHONPATH=. python3 forex/ricerca/prova_050/gennaio2015.py"""
import pandas as pd
from forex.ricerca import dati
from forex.ricerca.coppie import INCROCI, PRINCIPALI
from forex.ricerca.prova_050 import motore as M

giorno = pd.Timestamp("2015-01-15")
righe = []
for nome in PRINCIPALI + INCROCI:
    d = dati.minuti(nome, [2014, 2015]); d = d[d.index < "2015-02-01"]
    g = (d.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    gg = d.groupby(g).agg(dati.AGG); n = d.groupby(g).size(); gg = gg[(gg.index.dayofweek < 5) & (n >= 60)]
    cp = M.Coppia(nome, d, gg)
    for v in M.VERSIONI:
        df, saltate = M.operazioni(cp, v, pd.DatetimeIndex([giorno]))
        if len(df):
            df = M.spese_di(cp, df)
            righe.append((v, nome, len(df), len(saltate), df.netto.sum(), df.lordo.sum(), int((df.giorno != df.giorno_uscita).sum())))
        else: righe.append((v, nome, 0, len(saltate), 0.0, 0.0, 0))
r = pd.DataFrame(righe, columns=["versione", "coppia", "operazioni", "saltate", "netto", "lordo", "notti"])
r.to_csv(M.QUI / "gennaio2015.csv", index=False, float_format="%.6f")
x = r.groupby("versione")[["operazioni", "saltate", "netto", "lordo", "notti"]].sum()
x[["netto", "lordo"]] *= 5 / 56
print(x.to_string())
r["franco"] = r.coppia.str.contains("CHF")
print((r.groupby(["versione", "franco"]).netto.sum() * 5 / 56).to_string())
