"""Solo conteggi per le regole della prova 371: nessun rendimento calcolato."""
import os, sys
os.environ["OMP_NUM_THREADS"] = "1"
import pyarrow.parquet as pq
import pandas as pd
import numpy as np

R = "/home/user/agentic_trading_system/stock/ricerca"
sys.path.insert(0, R)
import serie_complete as sc

d = pq.read_table(R + "/dati/barre_tutte.parquet", columns=["col", "simbolo", "data", "c_r", "dollari"],
                  read_dictionary=["simbolo"]).to_pandas()
d["data"] = pd.to_datetime(d["data"])
d = d[(d.data <= "2024-12-31") & (d.dollari > 0)]
d = d.sort_values(["simbolo", "data"]).reset_index(drop=True)
g = d.groupby("simbolo", observed=True)
d["n"] = g.cumcount()
d["med"] = g.dollari.rolling(21, min_periods=15).median().reset_index(level=0, drop=True)
d["mese"] = d.data.dt.to_period("M")
u = d.groupby(["simbolo", "mese"], observed=True).tail(1)
u = u[(u.n >= 126) & (u.c_r >= 5) & (u.med > 0)][["col", "simbolo", "data", "mese", "c_r", "med"]].copy()
u["simbolo"] = u.simbolo.astype(str)
L = pd.read_parquet(R + "/dati/legame_tutte.parquet")
u = sc.attacca_serie(u, L=L)
print("colonne legame:", [c for c in u.columns if c not in ("col", "simbolo", "data", "mese", "c_r", "med")])
k = [c for c in u.columns if "cik" in c.lower()][0]
prova = u.simbolo.str.match(r"^(CBX|IGZ|ZBZX|IBO)")
u = u[u[k].notna() & ~prova]
u = u.sort_values(["mese", "med"], ascending=[True, False])
u["posto"] = u.groupby("mese").cumcount()
t = u[u.posto < 500]
a = t.groupby(t.mese.dt.year).agg(mesi=("mese", "nunique"), titoli_mese=("simbolo", "size"),
                                  sopra200=("c_r", lambda s: (s > 200).mean()),
                                  sopra400=("c_r", lambda s: (s > 400).mean()))
a["titoli_mese"] = (a.titoli_mese / a.mesi).round()
print(a.round(3).to_string())
print("soglia del 500mo, milioni $ (mediana):", round(t[t.posto == 499].med.median() / 1e6, 1))
x = t[t.mese == pd.Period("2019-06")].sample(10, random_state=1)
print("; ".join(f"{r.simbolo} {r.c_r:.0f}$ {r.med/1e6:.0f}M posto {r.posto}" for r in x.itertuples()))
