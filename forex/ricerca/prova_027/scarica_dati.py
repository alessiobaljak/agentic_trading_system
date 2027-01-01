"""Scarica cambi, tassi e prezzi al consumo e li taglia al 31/12/2024 appena letti.
  python3 -m forex.ricerca.prova_027.scarica_dati"""
import io, time, urllib.request, zipfile
from pathlib import Path
import pandas as pd
from forex.ricerca.prepara_tabelle import AREE

OUT = Path(__file__).parents[1] / "dati" / "p027"
FINE = "2024-12-31"
PAESI = dict(AREE, XM="EUR", SG="SGD")


def leggi(u):
    time.sleep(2)
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "ricerca-forex"}), timeout=300).read()


def bis(nome):
    z = zipfile.ZipFile(io.BytesIO(leggi(f"https://data.bis.org/static/bulk/{nome}_csv_flat.zip")))
    testa = pd.read_csv(z.open(z.namelist()[0]), nrows=0).columns
    return z, testa


def main():
    z = zipfile.ZipFile(io.BytesIO(leggi("https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip")))
    e = pd.read_csv(z.open(z.namelist()[0]), index_col=0, parse_dates=True).sort_index().loc[:FINE]
    e.to_csv(OUT / "bce.csv")

    z, testa = bis("WS_CBPOL")
    col = {c: c.split(":")[0] for c in testa}
    u = []
    for c in pd.read_csv(z.open(z.namelist()[0]), chunksize=300000, dtype=str,
                         usecols=lambda x: x.split(":")[0] in ("FREQ", "REF_AREA", "TIME_PERIOD", "OBS_VALUE")):
        c = c.rename(columns=col)
        c = c[(c.TIME_PERIOD >= "1998") & (c.TIME_PERIOD <= FINE)]
        u.append(c[c.TIME_PERIOD.str[:4] <= FINE[:4]])
    pd.concat(u).to_csv(OUT / "bis_tassi.csv.gz", index=False)
    s = leggi(f"https://data-api.ecb.europa.eu/service/data/FM/D.U2.EUR.4F.KR.DFR.LEV?format=csvdata&startPeriod=1999-01-01&endPeriod={FINE}")
    s = pd.read_csv(io.BytesIO(s))[["TIME_PERIOD", "OBS_VALUE"]]
    s[s.TIME_PERIOD <= FINE].to_csv(OUT / "bce_depositi.csv", index=False)

    z, testa = bis("WS_LONG_CPI")
    col = {c: c.split(":")[0] for c in testa}
    u = []
    for c in pd.read_csv(z.open(z.namelist()[0]), chunksize=300000, dtype=str):
        c = c.rename(columns=col)
        c = c[c.REF_AREA.str[:2].isin(PAESI) & (c.TIME_PERIOD >= "1996") & (c.TIME_PERIOD.str[:4] <= FINE[:4])]
        u.append(c[[k for k in ("FREQ", "REF_AREA", "UNIT_MEASURE", "TIME_PERIOD", "OBS_VALUE") if k in c.columns]])
    pd.concat(u).to_csv(OUT / "bis_prezzi.csv.gz", index=False)
    print("fatto")


if __name__ == "__main__":
    main()
