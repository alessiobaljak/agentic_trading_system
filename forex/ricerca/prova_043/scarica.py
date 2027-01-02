"""Prova 043: cambi e tassi, tagliati al 31 dicembre 2015 appena letti. python3 -m forex.ricerca.prova_043.scarica"""
from __future__ import annotations
import io, urllib.request, zipfile
from pathlib import Path
import pandas as pd

FUORI = Path(__file__).resolve().parents[1] / "dati" / "p043"
FINE = pd.Timestamp("2015-12-31")
VALUTE = "USD GBP JPY CHF AUD NZD CAD NOK SEK MXN ZAR PLN HUF CZK".split()
AREE = dict(US="USD", GB="GBP", JP="JPY", CH="CHF", AU="AUD", NZ="NZD", CA="CAD", SE="SEK", NO="NOK", PL="PLN", HU="HUF", CZ="CZK", MX="MXN", ZA="ZAR", XM="XM")


def leggi(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "ricerca-forex"}), timeout=180).read()


def cambi():
    z = zipfile.ZipFile(io.BytesIO(leggi("https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip")))
    d = pd.read_csv(z.open(z.namelist()[0]), index_col=0, parse_dates=True, na_values=["N/A"]).sort_index()
    d = d[d.index <= FINE]
    d[VALUTE].to_csv(FUORI / "cambi_bce.csv")


def tassi():
    z = zipfile.ZipFile(io.BytesIO(leggi("https://data.bis.org/static/bulk/WS_CBPOL_csv_flat.zip"))); u = []
    col = ["FREQ:Frequency", "REF_AREA:Reference area", "TIME_PERIOD:Time period or range", "OBS_VALUE:Observation Value"]
    for c in pd.read_csv(z.open(z.namelist()[0]), usecols=col, chunksize=500000, dtype=str):
        c = c[col]; c.columns = ["f", "a", "d", "v"]
        u.append(c[c.f.str.startswith("D") & (c.d >= "1998-01-01") & (c.d <= "2015-12-31")])
    d = pd.concat(u); d["a"] = d["a"].str[:2].map(AREE); d["v"] = pd.to_numeric(d["v"], errors="coerce")
    p = d.dropna().pivot_table(index="d", columns="a", values="v"); p.index = pd.to_datetime(p.index)
    p.rename_axis("giorno").to_csv(FUORI / "tassi_bri.csv")


def euro():
    u = "https://data-api.ecb.europa.eu/service/data/FM/D.U2.EUR.4F.KR.{}.LEV?format=csvdata&startPeriod=1999-01-01&endPeriod=2015-12-31"
    out = {}
    for n in ("MRR_FR", "MRR_MBR", "DFR"):
        e = pd.read_csv(io.BytesIO(leggi(u.format(n))))
        out[n] = pd.Series(pd.to_numeric(e["OBS_VALUE"], errors="coerce").to_numpy(float), index=pd.to_datetime(e["TIME_PERIOD"]))
    pd.DataFrame(out).rename_axis("giorno").to_csv(FUORI / "tassi_euro.csv")


if __name__ == "__main__":
    FUORI.mkdir(parents=True, exist_ok=True); cambi(); tassi(); euro()
    for f in sorted(FUORI.glob("*.csv")):
        d = pd.read_csv(f, index_col=0, parse_dates=True); print(f.name, d.shape, d.index.min().date(), d.index.max().date(), f.stat().st_size)
