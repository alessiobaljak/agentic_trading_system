"""Solo conteggi di copertura dei dati (nessun rendimento): colonne e righe fino al 31/12/2024."""
import pandas as pd
import pyarrow.parquet as pq

D = "/home/user/agentic_trading_system/stock/ricerca/dati/"
for f in ("p176d_barre.parquet", "barre_tutte.parquet"):
    p = pq.ParquetFile(D + f)
    print(f, p.metadata.num_rows, p.schema_arrow.names)
p = pq.read_table(D + "p176d_barre.parquet")
nomi = p.column_names
data = next(c for c in nomi if c.lower() in ("giorno", "data", "date", "t", "ts", "timestamp"))
simb = next(c for c in nomi if c.lower() in ("serie", "simbolo", "symbol", "s"))
d = p.select([data, simb]).to_pandas()
d["anno"] = pd.to_datetime(d[data], utc=True).dt.year
d = d[d.anno <= 2024]
g = d.groupby("anno").agg(righe=(simb, "size"), titoli=(simb, "nunique"), giorni=(data, "nunique"))
print((g.assign(titoli_al_giorno=(g.righe / g.giorni).round())).to_string())
