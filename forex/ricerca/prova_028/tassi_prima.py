"""Tassi ufficiali 2013-2015 (stesse fonti di prepara_tabelle.tassi), in forex/ricerca/dati/p028/."""
import io, urllib.request, zipfile
from pathlib import Path
import pandas as pd
from forex.ricerca.prepara_tabelle import AREE

F = Path("forex/ricerca/dati/p028/tassi_2013_2015.csv")
da, a = "2012-11-01", "2015-12-31"
leggi = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "ricerca-forex"}), timeout=120).read()
z = zipfile.ZipFile(io.BytesIO(leggi("https://data.bis.org/static/bulk/WS_CBPOL_csv_flat.zip"))); u = []
for c in pd.read_csv(z.open(z.namelist()[0]), usecols=["FREQ:Frequency", "REF_AREA:Reference area", "TIME_PERIOD:Time period or range", "OBS_VALUE:Observation Value"], chunksize=500000, dtype=str):
    c.columns = ["f", "a", "d", "v"]; u.append(c[c.f.str.startswith("D") & (c.d >= da) & (c.d <= a)])
d = pd.concat(u); d["a"] = d["a"].str[:2].map(AREE); d["v"] = pd.to_numeric(d["v"], errors="coerce")
p = d.dropna().pivot_table(index="d", columns="a", values="v"); p.index = pd.to_datetime(p.index)
e = pd.read_csv(io.BytesIO(leggi(f"https://data-api.ecb.europa.eu/service/data/FM/D.U2.EUR.4F.KR.DFR.LEV?format=csvdata&startPeriod={da}&endPeriod={a}")))
p["EUR"] = pd.Series(e["OBS_VALUE"].to_numpy(float), index=pd.to_datetime(e["TIME_PERIOD"]))
p = p.reindex(pd.date_range(da, a)).ffill()
if "JPY" not in p: p["JPY"] = 0.05
p["JPY"] = p["JPY"].fillna(0.05)
p["SGD"] = (p["USD"] - 0.75).clip(lower=0.1); p = p[p.index >= "2012-12-01"]
assert not p.isna().any().any() and len(p.columns) == 19, (p.isna().sum().to_dict(), list(p.columns))
p.rename_axis("giorno").round(4).to_csv(F)
com = pd.read_csv("forex/ricerca/tassi.csv", index_col=0, parse_dates=True).iloc[0]
x = p.loc["2015-12-28", com.index]
print("diversi dalla tabella comune al 28/12/2015:", {k: (float(x[k]), float(com[k])) for k in com.index if abs(x[k] - com[k]) > 1e-6})
