"""Rendimenti a due anni (2015-2024). Ogni file si taglia al 31/12/2024 appena letto; i grezzi restano solo in memoria."""
import io, json, ssl, time, urllib.request, zipfile
from pathlib import Path
import pandas as pd

DOVE = Path(__file__).parents[1] / "dati" / "p007"
DA, A = pd.Timestamp("2015-01-01"), pd.Timestamp("2024-12-31")


def prendi(url, accetta="*/*"):
    r = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (ricerca-forex)", "Accept": accetta})
    b = urllib.request.urlopen(r, timeout=180).read(); time.sleep(1.5); return b


def taglia(s):
    s = pd.to_numeric(s, errors="coerce").dropna().sort_index()
    return s[(s.index >= DA) & (s.index <= A)]


def usd():
    pezzi = []
    for a in range(2015, 2025):
        u = f"https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/{a}/all?type=daily_treasury_yield_curve&field_tdr_date_value={a}&page&_format=csv"
        d = pd.read_csv(io.BytesIO(prendi(u))); d.index = pd.to_datetime(d["Date"], format="%m/%d/%Y"); pezzi.append(d["2 Yr"])
    return taglia(pd.concat(pezzi))


def eur():
    u = "https://api.statistiken.bundesbank.de/rest/data/BBSIS/D.I.ZST.ZI.EUR.S1311.B.A604.R02XX.R.A.A._Z._Z.A?startPeriod=2015-01-01&endPeriod=2024-12-31"
    t = prendi(u, "application/vnd.bbk.data+csv-zip")
    if t[:2] == b"PK":
        z = zipfile.ZipFile(io.BytesIO(t)); t = z.read(z.namelist()[0])
    righe = [r.split(";") for r in t.decode("utf-8-sig").splitlines()]
    testa = righe[0]
    if "TIME_PERIOD" in testa:
        i, j = testa.index("TIME_PERIOD"), testa.index("OBS_VALUE"); coppie = [(r[i], r[j]) for r in righe[1:]]
    else:
        coppie = [(r[0], r[1]) for r in righe if len(r) > 1 and r[0][:2] == "20"]
    s = pd.Series([v.replace(",", ".") for _, v in coppie], index=pd.to_datetime([d for d, _ in coppie]))
    return taglia(s)


def gbp():
    z = zipfile.ZipFile(io.BytesIO(prendi("https://www.bankofengland.co.uk/-/media/boe/files/statistics/yield-curves/glcnominalddata.zip")))
    pezzi = []
    for n in z.namelist():
        if not any(k in n for k in ("2005 to 2015", "2016 to 2024")):
            continue
        d = pd.read_excel(io.BytesIO(z.read(n)), sheet_name="4. spot curve", header=None)
        riga = next(i for i in range(10) if str(d.iat[i, 0]).strip().lower().startswith("years"))
        col = next(j for j in range(1, d.shape[1]) if abs(float(d.iat[riga, j]) - 2) < 1e-6)
        x = d.iloc[riga + 1:, [0, col]]; date = pd.to_datetime(x.iloc[:, 0], errors="coerce")
        s = pd.Series(x.iloc[:, 1].to_numpy(), index=date); pezzi.append(s[s.index.notna()])
    return taglia(pd.concat(pezzi))


def jpy():
    t = prendi("https://www.mof.go.jp/english/policy/jgbs/reference/interest_rate/historical/jgbcme_all.csv").decode("cp932", "replace")
    righe = [r.split(",") for r in t.splitlines()]
    k = next(i for i, r in enumerate(righe) if r[0] == "Date"); j = righe[k].index("2Y")
    x = [(r[0], r[j]) for r in righe[k + 1:] if len(r) > j and r[0][:2] in ("19", "20")]
    return taglia(pd.Series([v for _, v in x], index=pd.to_datetime([d for d, _ in x], format="%Y/%m/%d")))


def aud():
    t = prendi("https://www.rba.gov.au/statistics/tables/csv/f2-data.csv").decode("utf-8-sig", "replace")
    righe = [r.split(",") for r in t.splitlines()]
    k = next(i for i, r in enumerate(righe) if r[0] == "Series ID"); j = righe[k].index("FCMYGBAG2D")
    x = [(r[0], r[j]) for r in righe[k + 1:] if len(r) > j and r[0]]
    return taglia(pd.Series([v for _, v in x], index=pd.to_datetime([d for d, _ in x], format="%d-%b-%Y")))


def sek():
    d = json.loads(prendi("https://api.riksbank.se/swea/v1/Observations/SEGVB2YC/2015-01-01/2024-12-31", "application/json"))
    return taglia(pd.Series([r["value"] for r in d], index=pd.to_datetime([r["date"] for r in d])))


if __name__ == "__main__":
    DOVE.mkdir(parents=True, exist_ok=True)
    for v, f in (("USD", usd), ("EUR", eur), ("GBP", gbp), ("JPY", jpy), ("AUD", aud), ("SEK", sek)):
        dest = DOVE / f"rend_{v}.csv"
        if dest.exists():
            continue
        try:
            s = f(); s.rename("rendimento").rename_axis("data").to_csv(dest)
            print(v, len(s), s.index[0].date(), s.index[-1].date(), flush=True)
        except Exception as e:  # noqa: BLE001
            print(v, "ERRORE", repr(e)[:200], flush=True)
