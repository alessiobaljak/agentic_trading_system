"""Prova 366: controlli sulle operazioni (coerenza minuti/giornaliere, prezzi, uscite, date) e numeri per il rapporto."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

R = Path("/home/user/agentic_trading_system/stock/ricerca")
T, P = R / "dati" / "p366" / "tmp", R / "prova_366"
casi = pd.read_parquet(T / "casi.parquet")
m = pd.concat([pd.read_parquet(f, columns=["sim", "data", "min", "l", "h", "c"]) for f in sorted(T.glob("m_*.parquet"))])
m = m[(m["min"] >= 570) & (m["min"] < 960)]
g = m.groupby(["sim", "data"]).agg(lmin=("l", "min"), hmin=("h", "max"), n=("l", "size")).reset_index()
k = casi.merge(g, left_on=["sim", "T"], right_on=["sim", "data"], how="left", suffixes=("", "_m"))
print("casi", len(k), "| senza minuti", int(k.n.isna().sum()))
k = k[k.n.notna()]
print("minimo minuti contro giornaliera oltre 1%:", int(((k.lmin / k.lT - 1).abs() > 0.01).sum()), "| massimo oltre 1%:", int(((k.hmin / k.hT - 1).abs() > 0.01).sum()))
x70 = k[k.lT <= k.chiusura_prima * 0.70]
print("giornaliera sotto 70% ma minuti no:", int((x70.lmin > x70.chiusura_prima * 0.70).sum()), "su", len(x70))
w = m[m["min"] < 660].groupby(["sim", "data"]).l.min().rename("l11").reset_index()
j = casi.merge(w, left_on=["sim", "T"], right_on=["sim", "data"], suffixes=("", "_m"))
t = j[j.l11 <= j.chiusura_prima * 0.70]
print("tocco 70% fra 9:30 e 11:00 per anno:", t.groupby(t["T"].dt.year).size().to_dict())
for v in "ABC":
    o = pd.read_csv(P / f"operazioni_{v}.csv", parse_dates=["giorno"]).merge(casi[["sim", "T", "lT", "hT", "cT", "chiusura_prima", "col"]], left_on=["sim", "giorno"], right_on=["sim", "T"])
    fuori = (o.prezzo < o.lT * 0.99) | (o.prezzo > o.hT * 1.01)
    ch = o[o.motivo == "chiusura"]
    print(v, "prezzo fuori dal giorno:", int(fuori.sum()), "| vendita in asta lontana oltre 5% dalla chiusura giornaliera:", int(((ch.uscita / ch.cT - 1).abs() > 0.05).sum()),
          "| serie ripetute stesso giorno:", int(o.duplicated(["col", "giorno"]).sum()), "| giorni con 4 posti:", int((o.groupby("giorno").size() >= 4).sum()))
o = pd.read_csv(P / "operazioni_A.csv", parse_dates=["giorno"])
d = pd.DatetimeIndex(pd.read_csv(R / "dati" / "SPY.csv", parse_dates=["Date"]).Date)
d = d[(d >= "2016-01-01") & (d <= "2024-12-31")]
n = o.groupby("giorno").size().reindex(d, fill_value=0).rolling(5).sum()
print("A: sedute con piu' di 3 operazioni in 5 sedute (limite del trader giornaliero):", int((n > 3).sum()))
print("A: 10 migliori, somma netta", round(o.netto.nlargest(10).sum()), "| totale netto", round(o.netto.sum()), "| 10 peggiori", round(o.netto.nsmallest(10).sum()))
print("A peggiori:", [(a, str(b.date()), round(c, 2)) for a, b, c in o.nsmallest(4, "rendimento")[["sim", "giorno", "rendimento"]].values])
print("A migliori:", [(a, str(b.date()), round(c, 2)) for a, b, c in o.nlargest(4, "rendimento")[["sim", "giorno", "rendimento"]].values])
print("A media netta per anno:", {int(a): round(float(v) * 100, 2) for a, v in o.groupby(o.giorno.dt.year).rendimento.mean().items()})
