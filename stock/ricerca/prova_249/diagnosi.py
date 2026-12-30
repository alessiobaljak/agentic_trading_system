"""Prova 249: da dove vengono le societa' senza dato (solo conteggi, nessun rendimento). Non cambia il risultato della misura scritta nelle regole."""
import numpy as np
import pandas as pd
from pathlib import Path
from stock.ricerca.prova_249.scarica import D

QUI = Path(__file__).parent
p = pd.read_parquet(D / "punteggi.parquet")
d = pd.read_parquet(D / "debito.parquet").dropna(subset=["end", "filed", "val"])
d["end"], d["filed"] = pd.to_datetime(d.end), pd.to_datetime(d.filed)
a = {c: x for c, x in d[d.tag == "Assets"].groupby("cik")}
t = {c: x for c, x in d[d.tag == "LongTermDebtCurrent"].groupby("cik")}
R = []
for r in p.itertuples():
    sa = np.isfinite(r.cik)
    x, y = a.get(r.cik), t.get(r.cik)
    ha_a = x is not None and bool(((x.filed <= r.g) & (x.end >= r.g - pd.Timedelta(200, "D"))).any())
    mai = y is not None and bool((y.filed <= r.g).any())
    rec = y is not None and bool(((y.filed <= r.g) & (y.end >= r.g - pd.Timedelta(200, "D"))).any())
    eta400 = y is not None and bool(((y.filed <= r.g) & (y.end >= r.g - pd.Timedelta(400, "D"))).any())
    R.append((r.g, True, sa, ha_a, mai, eta400, rec, np.isfinite(r.punteggio), y is not None))
c = ["g", "societa", "con_numero_sec", "attivo_recente", "voce_debito_gia_depositata", "voce_debito_entro_400_giorni", "voce_debito_entro_200_giorni", "con_punteggio", "voce_debito_in_qualunque_data_fino_al_2024"]
m = pd.DataFrame(R, columns=c).groupby("g").sum()
m.to_csv(QUI / "copertura_diagnosi.csv")
print(m.mean().round(1).to_string())
q = p[(p.sim == "AAPL")].iloc[::24]
print(q[["g", "sim", "punteggio", "bilancio", "deposito"]].to_string(index=False))
