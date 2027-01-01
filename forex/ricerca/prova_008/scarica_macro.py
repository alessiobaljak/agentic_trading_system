"""Prezzi al consumo (Banca dei regolamenti) e disoccupazione (OCSE), tagliati al 2024, in dati/p008/."""
import io, re, zipfile, urllib.request
from pathlib import Path
import pandas as pd

D = Path(__file__).parents[1] / "dati" / "p008"
OCSE = "https://sdmx.oecd.org/public/rest/data/OECD.SDD.TPS,DSD_LFS@DF_IALFS_UNE_M,1.0/"


def prendi(url, accetta="*/*"):
    r = urllib.request.Request(url, headers={"User-Agent": "client-di-ricerca", "Accept": accetta})
    return urllib.request.urlopen(r, timeout=120).read()


def prezzi():
    z = zipfile.ZipFile(io.BytesIO(prendi("https://data.bis.org/static/bulk/WS_LONG_CPI_csv_col.zip")))
    d = pd.read_csv(io.BytesIO(z.read(z.namelist()[0])), low_memory=False)
    meta = [c for c in d.columns if not re.match(r"^\d{4}", c)]
    tieni = [c for c in d.columns if re.match(r"^(201[3-9]|202[0-4])(-\d\d|-Q\d)?$", c)]
    d = d[d["REF_AREA"].isin("US XM GB JP CH AU NZ CA SE NO".split()) & d["UNIT_MEASURE"].astype(str).str.startswith("628")]
    d[meta + tieni].to_csv(D / "cpi.csv", index=False)


def disoccupazione():
    a = "application/vnd.sdmx.data+csv; charset=utf-8"
    coda = "?startPeriod=2013-01&endPeriod=2024-12"
    (D / "une.csv").write_bytes(prendi(OCSE + "USA+GBR+JPN+CHE+AUS+NZL+CAN+SWE+NOR..PT_LF_SUB._Z.Y+N._T.Y_GE15..M+Q" + coda, a))
    (D / "ea.csv").write_bytes(prendi(OCSE + "EA..PT_LF_SUB._Z.Y._T.Y_GE15..M" + coda, a))


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True); prezzi(); disoccupazione()
