"""Passo 3: conta i programmi nuovi del 2019 con tutti i filtri delle regole, quante posizioni stanno aperte insieme e stampa 10 casi a caso da leggere. Nessun rendimento."""
import json
from pathlib import Path
import numpy as np, pandas as pd

T = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p356/tmp")
r = pd.DataFrame([json.loads(x) for x in (T / "letti.jsonl").read_text().splitlines()])
r["data"] = pd.to_datetime(r.data)
print("letti", len(r), "con programma", int(r.atm.sum()), "di cui azioni ordinarie", int((r.atm & r.azioni).sum()))
a = r[r.atm & r.azioni].sort_values("data")
nuovi = []
for x in a[a.data.dt.year == 2019].itertuples():
    prima = a[(a.cik == x.cik) & (a.data < x.data) & (a.data >= x.data - pd.Timedelta(365, "D"))]
    if prima.empty:
        nuovi.append(x.Index)
n = a.loc[nuovi].drop_duplicates("cik")
c = pd.read_parquet(T / "cand.parquet")[["file", "simbolo", "c_r", "dv"]].drop_duplicates("file")
n = n.merge(c, on="file", how="left")
print("programmi nuovi 2019:", len(n), "per trimestre:", n.data.dt.quarter.value_counts().sort_index().to_dict())
print("con importo letto:", int(n.importo.notna().sum()), "prezzo mediano", round(float(n.c_r.median()), 2), "scambi mediani (milioni)", round(float(n.dv.median()) / 1e6, 1))
print("prezzo oltre 500 $ (quota di una posizione):", int((n.c_r > 500).sum()))
g = pd.bdate_range("2019-01-01", "2019-12-31")
for t in (63, 126):
    ap = np.array([((n.data <= d) & (n.data > d - pd.Timedelta(int(t * 365 / 252), "D"))).sum() for d in g])
    print(f"aperte insieme nel 2019 con tenuta {t} (ultimo trimestre):", int(np.median(ap[-60:])), "massimo", int(ap.max()))
n.to_csv(T / "nuovi2019.csv", index=False)
for x in n.sample(10, random_state=1).itertuples():
    print(x.simbolo, x.data.date(), x.file.split("/")[-2], "|", str(x.inizio)[:260].replace("\n", " "))
