"""Coppie 424B5 con prezzo da 5 $ e scambi mediani da 2 milioni di dollari il giorno prima del primo prospetto."""
import pandas as pd, numpy as np
from pathlib import Path

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p362/tmp")
DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
C = pd.read_parquet(QUI / "coppie.parquet")
C = C[(C.m1 == "424B5") & C.m0.isin(["424B5", "424B2"])].copy()
print("coppie con secondo prospetto 424B5 e primo 424B5 o 424B2:", len(C))
L = pd.read_parquet(DATI / "legame_tutte.parquet")
L["cik"] = L.cik.astype("int64")
m = C.reset_index(drop=True).reset_index().merge(L[["col", "simbolo", "cik", "da", "a"]], on="cik")
m = m[(m.da <= m.d0) & (m.a >= m.d0)]
B = pd.read_parquet(DATI / "barre_tutte.parquet", columns=["col", "simbolo", "data", "c_r", "dollari"], filters=[("col", "in", list(m.col.unique()))])
B = B[(B.data >= "2018-08-01") & (B.data <= "2020-01-31") & (B.dollari > 0)].sort_values(["col", "data"])
per = {k: v for k, v in B.groupby("col")}
R = []
for r in m.itertuples():
    v = per.get(r.col)
    if v is None:
        continue
    p = v[v.data < r.d0].tail(21)
    if len(p) < 15 or (r.d0 - p.data.iloc[-1]).days > 10:
        continue
    R.append((r.index, r.col, r.simbolo, float(p.c_r.iloc[-1]), float(p.dollari.median())))
R = pd.DataFrame(R, columns=["index", "col", "simbolo", "prezzo", "dollari"]).sort_values("dollari", ascending=False).drop_duplicates("index")
S = C.reset_index(drop=True).reset_index().merge(R, on="index")
print("con una serie di prezzi il giorno prima:", len(S))
S = S[(S.prezzo >= 5) & (S.dollari >= 2e6)]
S.to_parquet(QUI / "scelte.parquet", index=False)
print("con prezzo e scambi:", len(S), "società", S.cik.nunique(), "documenti da scaricare", len(set(S.f0) | set(S.f1)))
print("per giorni di calendario fra i due:", np.histogram((S.d1 - S.d0).dt.days, bins=[0, 2, 3, 4, 6, 10, 21])[0].tolist())
