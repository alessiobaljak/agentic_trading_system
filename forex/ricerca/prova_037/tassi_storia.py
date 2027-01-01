"""Tassi ufficiali 2013-2015 (memoria del segnale), stesse fonti e trattamento di prepara_tabelle.tassi. Scrive in dati/p037/."""
import io, urllib.request, zipfile
from pathlib import Path
import pandas as pd
from forex.ricerca.prepara_tabelle import AREE

FUORI = Path(__file__).resolve().parents[1] / "dati" / "p037" / "tassi_storia.csv"
da, a = "2013-06-01", "2015-12-31"
leggi = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "ricerca-forex"}), timeout=120).read()
z = zipfile.ZipFile(io.BytesIO(leggi("https://data.bis.org/static/bulk/WS_CBPOL_csv_flat.zip"))); u = []
for c in pd.read_csv(z.open(z.namelist()[0]), usecols=["FREQ:Frequency", "REF_AREA:Reference area", "TIME_PERIOD:Time period or range", "OBS_VALUE:Observation Value"], chunksize=500000, dtype=str):
    c.columns = ["f", "a", "d", "v"]; u.append(c[c.f.str.startswith("D") & (c.d >= da) & (c.d <= a)])
d = pd.concat(u); d["a"] = d["a"].str[:2].map(AREE); d["v"] = pd.to_numeric(d["v"], errors="coerce")
p = d.dropna().pivot_table(index="d", columns="a", values="v"); p.index = pd.to_datetime(p.index)
e = pd.read_csv(io.BytesIO(leggi(f"https://data-api.ecb.europa.eu/service/data/FM/D.U2.EUR.4F.KR.DFR.LEV?format=csvdata&startPeriod={da}&endPeriod={a}")))
p["EUR"] = pd.Series(e["OBS_VALUE"].to_numpy(float), index=pd.to_datetime(e["TIME_PERIOD"]))
p = p.reindex(pd.date_range(da, a)).ffill()
if "JPY" not in p.columns: p["JPY"] = float("nan")
print("giorni con yen dalla fonte:", int(p["JPY"].notna().sum()))
p["JPY"] = p["JPY"].fillna(0.05)
p["SGD"] = (p["USD"] - 0.75).clip(lower=0.1)
print("mancanti per valuta:", {k: int(v) for k, v in p.isna().sum().items() if v})
p.rename_axis("giorno").round(4).to_csv(FUORI)
comune = pd.read_csv(Path(__file__).resolve().parents[1] / "tassi.csv", index_col=0, parse_dates=True)
g = pd.date_range("2015-12-28", "2015-12-31"); c = comune.reindex(g).ffill(); m = p.reindex(g)[c.columns]
print("differenze con la tabella comune sui giorni comuni:", int(((m - c).abs() > 1e-6).sum().sum()), "colonne", len(c.columns))
print(p[["USD", "EUR", "GBP", "SGD", "TRY"]].iloc[[0, 200, 500, -1]].to_string())
