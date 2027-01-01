"""Rifà le due tabelle piccole salvate nel repository: differenze.csv (da dati/differenze/) e tassi.csv (banche centrali).
  python3 -m forex.ricerca.prepara_tabelle differenze | tassi"""
import io, sys, urllib.request, zipfile
from pathlib import Path
import pandas as pd
QUI = Path(__file__).parent
AREE = dict(US="USD", GB="GBP", JP="JPY", CH="CHF", AU="AUD", NZ="NZD", CA="CAD", SE="SEK", NO="NOK", DK="DKK", PL="PLN", HU="HUF", CZ="CZK", MX="MXN", ZA="ZAR", TR="TRY", HK="HKD")


def differenze():
    righe = []
    for f in sorted((QUI / "dati/differenze").glob("*.csv")):
        d = pd.read_csv(f); c, am = f.stem.split("_"); d.insert(0, "anno", int(am[:4])); d.insert(0, "coppia", c); righe.append(d)
    t = pd.concat(righe); t = t[t["minuti"] >= 30]
    t[["coppia", "anno", "giorno", "ora", "minuti", "media", "mediana", "p90"]].to_csv(QUI / "differenze.csv", index=False, float_format="%.6g")
    print(t["coppia"].nunique(), "coppie", len(t), "righe")


def tassi():
    """Tassi ufficiali al giorno dalla Banca dei regolamenti internazionali; euro = tasso sui depositi della Banca centrale europea (dal suo sito)."""
    leggi = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "ricerca-forex"}), timeout=120).read()
    z = zipfile.ZipFile(io.BytesIO(leggi("https://data.bis.org/static/bulk/WS_CBPOL_csv_flat.zip"))); u = []
    for c in pd.read_csv(z.open(z.namelist()[0]), usecols=["FREQ:Frequency", "REF_AREA:Reference area", "TIME_PERIOD:Time period or range", "OBS_VALUE:Observation Value"], chunksize=500000, dtype=str):
        c.columns = ["f", "a", "d", "v"]; u.append(c[c.f.str.startswith("D") & (c.d >= "2015-06-01") & (c.d <= "2024-12-31")])
    d = pd.concat(u); d["a"] = d["a"].str[:2].map(AREE); d["v"] = pd.to_numeric(d["v"], errors="coerce")
    p = d.dropna().pivot_table(index="d", columns="a", values="v"); p.index = pd.to_datetime(p.index)
    e = pd.read_csv(io.BytesIO(leggi("https://data-api.ecb.europa.eu/service/data/FM/D.U2.EUR.4F.KR.DFR.LEV?format=csvdata&startPeriod=2015-06-01&endPeriod=2024-12-31")))
    p["EUR"] = pd.Series(e["OBS_VALUE"].to_numpy(float), index=pd.to_datetime(e["TIME_PERIOD"])); p = p.reindex(pd.date_range("2015-06-01", "2024-12-31")).ffill()
    p["JPY"] = p["JPY"].fillna(0.05)                      # fino a gennaio 2016 la banca del Giappone non aveva un tasso obiettivo: era quasi zero
    p["SGD"] = (p["USD"] - 0.75).clip(lower=0.1)          # Singapore non ha un tasso ufficiale: stima
    p = p[p.index >= "2015-12-28"]; p = p[(p != p.shift()).any(axis=1)]
    p.rename_axis("giorno").round(4).to_csv(QUI / "tassi.csv"); print(p.iloc[[0, -1]].T, len(p))


if __name__ == "__main__": {"differenze": differenze, "tassi": tassi}[sys.argv[1]]()
