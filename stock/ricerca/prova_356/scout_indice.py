"""Passo 1 del conteggio: gli indici trimestrali della SEC 2018-2019, solo le righe 424B5; poi i filtri di prezzo, scambi e settore."""
import time, urllib.request, sys
from pathlib import Path
import numpy as np, pandas as pd

sys.path.insert(0, "/home/user/agentic_trading_system")
from stock.ricerca.serie_complete import attacca_serie

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
T = D / "p356" / "tmp"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
R = []
for a in (2018, 2019):
    for q in (1, 2, 3, 4):
        u = f"https://www.sec.gov/Archives/edgar/full-index/{a}/QTR{q}/form.idx"
        t = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read().decode("latin-1")
        time.sleep(2)
        for x in t.splitlines():
            if x.startswith("424B5 "):
                p = x.split()
                R.append((int(p[-3]), p[-2], p[-1]))
f = pd.DataFrame(R, columns=["cik", "data", "file"])
f["data"] = pd.to_datetime(f.data)
f.to_parquet(T / "i424.parquet", index=False)
print("424B5 2018-2019:", len(f), "societa", f.cik.nunique(), "nel 2019:", int((f.data.dt.year == 2019).sum()))

b = pd.read_parquet(D / "barre_tutte.parquet", columns=["col", "simbolo", "data", "c_r", "dollari"])
b = b[(b.data >= "2017-11-01") & (b.data <= "2019-12-31")].sort_values(["col", "data"])
b["dv"] = b.groupby("col").dollari.transform(lambda s: s.rolling(20, min_periods=20).mean())
L = pd.read_parquet(D / "legame_tutte.parquet")
b = attacca_serie(b, L=L).dropna(subset=["cik"])
b["cik"] = b.cik.astype("int64")
# ultimo giorno di borsa prima del deposito
b = b.sort_values("data")
f = f.sort_values("data")
m = pd.merge_asof(f, b, on="data", by="cik", allow_exact_matches=False, tolerance=pd.Timedelta(7, "D"))
m = m.dropna(subset=["col"])
print("con serie di prezzi:", len(m), "nel 2019:", int((m.data.dt.year == 2019).sum()))
s = pd.read_csv(D / "sec_sic.csv")
print("colonne sic:", list(s.columns))
m = m[(m.c_r >= 5) & (m.dv >= 2e6)]
print("prezzo >=5 e scambi >=2M:", len(m), "nel 2019:", int((m.data.dt.year == 2019).sum()), "societa 2019:", m[m.data.dt.year == 2019].cik.nunique())
m.to_parquet(T / "cand.parquet", index=False)
