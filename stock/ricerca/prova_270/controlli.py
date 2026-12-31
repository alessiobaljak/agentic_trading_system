"""Prova 270: controlli dei dati (prezzi e struttura della tavola BEA). Nessun rendimento."""
import json
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd

from scarica import DATI, FONDI, XLSX

spy = pd.read_csv(DATI / "yahoo_SPY.csv", index_col=0)
giorni = spy.index[(spy.index >= "2015-01-01")]
fz = json.loads((DATI / "frazionamenti.json").read_text())
print("giorni SPY 2015-2024:", len(giorni), giorni[0], giorni[-1])
for s in FONDI + ["SPY"]:
    d = pd.read_csv(DATI / f"yahoo_{s}.csv", index_col=0)
    d = d[d.index >= "2015-01-01"]
    manca = len(giorni.difference(d.index))
    nan = int(d[["Open", "Close", "Adj"]].isna().sum().sum())
    zero = int((d["Volume"] == 0).sum())
    salti = int((d["Adj"].pct_change().abs() > 0.18).sum())
    fuori = int(((d["Open"] / d["Close"].shift(1) - 1).abs() > 0.18).sum())
    if manca or nan or zero or salti or fuori or d.index.duplicated().any():
        date = list(d.index[(d["Adj"].pct_change().abs() > 0.18)])[:6]
        print(s, "mancano", manca, "nan", nan, "volume0", zero, "salti", salti, date, "salti apertura", fuori)
# prezzo vero: fattore contro i grezzi Alpaca gia' salvati, dove ci sono
for s in FONDI:
    f = DATI.parent / f"alpaca_{s}_1Day_2015-01-01_2024-12-31_raw.csv.gz"
    if not f.exists():
        continue
    a = pd.read_csv(f)
    a.index = a.iloc[:, 0].astype(str).str[:10]
    col = "Close"
    d = pd.read_csv(DATI / f"yahoo_{s}.csv", index_col=0)
    fatt = pd.Series(1.0, index=d.index)
    for data, r in fz[s]:
        fatt[d.index < data] *= r
    q = (a[col] / (d["Close"] * fatt)).dropna()
    print("grezzo/ricostruito", s, len(q), "mediana", round(float(q.median()), 4), "min", round(float(q.min()), 3), "max", round(float(q.max()), 3))
print("chiusura Yahoo 31/12/2024:", {s: round(float(pd.read_csv(DATI / f"yahoo_{s}.csv", index_col=0)["Close"].iloc[-1]), 1) for s in FONDI})
wb = openpyxl.load_workbook(DATI / XLSX, read_only=True)
print("fogli:", wb.sheetnames[:4], wb.sheetnames[-3:])
righe = list(wb["2014"].iter_rows(values_only=True))
for i, r in enumerate(righe[:8]):
    print(i, [str(x)[:14] for x in r[:6]], len(r))
print("righe", len(righe), "codici colonna:", [str(x) for x in righe[5][2:] if x is not None])
