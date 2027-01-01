"""Prova 025: posizioni, cambi di riferimento e tassi ufficiali. Tutto tagliato al 31 dicembre 2015 appena letto.
  python3 -m forex.ricerca.prova_025.scarica_dati [posizioni|cambi|tassi]"""
import io, sys, urllib.parse, urllib.request, zipfile
from pathlib import Path
import pandas as pd

DATI = Path(__file__).parents[1] / "dati" / "p025"
FINE = "2015-12-31"
CODICI = {"099741": "EUR", "096742": "GBP", "097741": "JPY", "092741": "CHF", "090741": "CAD", "232741": "AUD", "112741": "NZD"}
VALUTE = ["USD", "GBP", "JPY", "CHF", "AUD", "NZD", "CAD"]
AREE = dict(US="USD", GB="GBP", JP="JPY", CH="CHF", AU="AUD", NZ="NZD", CA="CAD", XM="EUR")


def leggi(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "ricerca-forex"}), timeout=300).read()


def posizioni():
    q = {"$select": "report_date_as_yyyy_mm_dd,cftc_contract_market_code,market_and_exchange_names,noncomm_positions_long_all,noncomm_positions_short_all,open_interest_all",
         "$where": f"report_date_as_yyyy_mm_dd between '1996-01-01T00:00:00' and '{FINE}T23:59:59' and cftc_contract_market_code in ({','.join(repr(c) for c in CODICI)})",
         "$order": "report_date_as_yyyy_mm_dd", "$limit": "50000"}
    (DATI / "posizioni.json").write_bytes(leggi("https://publicreporting.cftc.gov/resource/6dca-aqww.json?" + urllib.parse.urlencode(q)))


def cambi():
    z = zipfile.ZipFile(io.BytesIO(leggi("https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip")))
    d = pd.read_csv(z.open(z.namelist()[0]), dtype=str)
    d = d[d["Date"] <= FINE]
    d = d[["Date"] + VALUTE].set_index("Date").sort_index().apply(pd.to_numeric, errors="coerce")
    d.to_csv(DATI / "cambi.csv")


def tassi():
    z = zipfile.ZipFile(io.BytesIO(leggi("https://data.bis.org/static/bulk/WS_CBPOL_csv_flat.zip")))
    u = []
    col = ["FREQ:Frequency", "REF_AREA:Reference area", "TIME_PERIOD:Time period or range", "OBS_VALUE:Observation Value"]
    for c in pd.read_csv(z.open(z.namelist()[0]), usecols=col, chunksize=500000, dtype=str):
        c = c[col]
        c.columns = ["f", "a", "d", "v"]
        u.append(c[c.f.str.startswith("D") & (c.d >= "1998-12-01") & (c.d <= FINE)])
    d = pd.concat(u)
    d["a"] = d["a"].str[:2].map(AREE)
    d = d.dropna(subset=["a"])
    d["v"] = pd.to_numeric(d["v"], errors="coerce")
    d.pivot_table(index="d", columns="a", values="v", dropna=False).to_csv(DATI / "tassi_grezzi.csv")
    e = pd.read_csv(io.BytesIO(leggi(f"https://data-api.ecb.europa.eu/service/data/FM/D.U2.EUR.4F.KR.DFR.LEV?format=csvdata&startPeriod=2008-11-01&endPeriod={FINE}")))
    e[["TIME_PERIOD", "OBS_VALUE"]].to_csv(DATI / "depositi.csv", index=False)


if __name__ == "__main__":
    DATI.mkdir(parents=True, exist_ok=True)
    for n in sys.argv[1:]:
        globals()[n]()
        print("fatto", n)
