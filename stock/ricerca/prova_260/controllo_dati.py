"""Controllo dei dati della prova 260, prima di ogni rendimento: aperture vere, buchi, stacchi, tassi."""
from pathlib import Path
import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
DATI = QUI.parent / "dati"

d = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")
assert d.index.is_monotonic_increasing and not d.index.duplicated().any()
assert d.index.max() <= pd.Timestamp("2024-12-31")
prima = d["Close"].shift(1)
copia = (d["Open"] - prima).abs() < 0.0005
apre_chiude = (d["Open"] - d["Close"]).abs() < 0.0005
fuori = (d["Open"] > d["High"] + 0.01) | (d["Open"] < d["Low"] - 0.01) | (d["Close"] > d["High"] + 0.01) | (d["Close"] < d["Low"] - 0.01)
notte = d["Open"] / prima - 1
righe = []
for a, g in d.groupby(d.index.year):
    righe.append({"anno": a, "giorni": len(g), "copie": float(copia[g.index].mean()), "apre_uguale_chiude": float(apre_chiude[g.index].mean()),
                  "fuori_minimo_massimo": int(fuori[g.index].sum()), "volume_zero": int((g["Volume"] <= 0).sum()),
                  "scarto_assoluto_medio_notte": float(notte[g.index].abs().mean())})
t = pd.DataFrame(righe)
(QUI / "risultati").mkdir(exist_ok=True)
t.to_csv(QUI / "risultati" / "controllo_aperture.csv", index=False)

salti = d.index.to_series().diff().dt.days
f = d["Adj Close"] / d["Close"]
D = d["Close"].shift(1) * (1 - f.shift(1) / f)
stacchi = D[D.abs() > 0.01]
stacchi.rename("dividendo").to_csv(QUI / "risultati" / "stacchi.csv")

r = pd.read_csv(DATI / "p260" / "fred_DTB3_1992_2024.csv")
r.columns = ["data", "tasso"]
r = pd.Series(pd.to_numeric(r["tasso"], errors="coerce").values, index=pd.to_datetime(r["data"])).dropna()
v = pd.read_csv(DATI / "p61_fred_DTB3.csv")
v.columns = ["data", "tasso"]
v = pd.Series(pd.to_numeric(v["tasso"], errors="coerce").values, index=pd.to_datetime(v["data"])).dropna()
com = v.index.intersection(r.index)

print(t[["anno", "copie", "apre_uguale_chiude", "fuori_minimo_massimo"]].head(19).round(3).to_string(index=False))
print("copie massime dal 2012:", round(float(t[t.anno >= 2012].copie.max()), 3), "| salti oltre 5 giorni:", [str(x.date()) for x in salti[salti > 5].index],
      "| volume zero:", int(t.volume_zero.sum()))
print("stacchi:", len(stacchi), "min", round(float(stacchi.min()), 3), "max", round(float(stacchi.max()), 3), "negativi", int((stacchi < 0).sum()),
      "| per anno non 4:", {int(a): int(n) for a, n in stacchi.groupby(stacchi.index.year).size().items() if n != 4})
print("tassi: differenze con p61 dal 2006:", int((abs(r[com] - v[com]) > 1e-9).sum()), "su", len(com), "| mancanti in p61:", len(v.index.difference(r.index)))
