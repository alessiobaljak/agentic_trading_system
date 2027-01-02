"""Prova 357: raccoglie i file di passaggio del riconteggio in due file stabili (casi e prezzi) in dati/p357/."""
from pathlib import Path
import pandas as pd

BASE = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p357")
T = BASE / "tmp"
v = pd.read_parquet(T / "r_casi.parquet")
v.to_parquet(BASE / "casi.parquet", index=False)
R = []
for chiave in ["IWM"] + v.chiave.tolist():
    a = pd.read_parquet(T / f"r_px_{chiave}_all.parquet")
    r = pd.read_parquet(T / f"r_px_{chiave}_raw.parquet")
    d = a[a.v > 0][["g", "o", "c"]].merge(r[r.v > 0][["g", "o", "c"]], on="g", suffixes=("_a", "_r"))
    R.append(d.assign(chiave=chiave, g=pd.to_datetime(d.g)))
pd.concat(R, ignore_index=True).to_parquet(BASE / "prezzi.parquet", index=False)
idx = pd.concat([pd.read_parquet(f) for f in T.glob("r_idx_*.parquet")])
idx[idx.modulo.isin(["N-2", "N-54A"])][["cik"]].drop_duplicates().to_parquet(BASE / "fondi.parquet", index=False)
print("casi", len(v), "titoli con prezzi", len(R))
