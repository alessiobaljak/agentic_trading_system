"""Scarica i dati della sezione 11. Ogni file si taglia al 31 dicembre 2024 in memoria: l'originale non si scrive mai su disco.
Uso: python3 -m forex.ricerca.prova_085.scarica bce fred yahoo cleveland giappone norges conti_esteri bis calendario"""
from __future__ import annotations
import csv, io, json, re, sys, time, unicodedata, zipfile
from pathlib import Path
import openpyxl
import pandas as pd
import requests

DATI = Path(__file__).parents[1] / "dati" / "p085"
FINE = pd.Timestamp("2024-12-31")
UA = {"User-Agent": "Mozilla/5.0"}
PAESI = "US DE JP GB CH AU NZ CA SE NO MX ZA PL HU CZ".split()
DISOCC = "US DE JP GB AU CA SE NO MX PL HU CZ".split()


def prendi(url, ua=UA, **k):
    for i in range(4):
        r = requests.get(url, headers=ua, timeout=120, **k)
        if r.status_code == 200:
            return r
        time.sleep(5 * (i + 1))
    raise RuntimeError(f"{url}: {r.status_code}")


def bce():
    z = zipfile.ZipFile(io.BytesIO(prendi("https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip").content))
    d = pd.read_csv(z.open(z.namelist()[0]), parse_dates=["Date"])
    d = d[d["Date"] <= FINE].sort_values("Date")
    d.to_csv(DATI / "bce.csv.gz", index=False)
    print("bce", len(d), d["Date"].min().date(), d["Date"].max().date())


def fred():
    nomi = ["DFF"] + [f"IRLTLT01{p}M156N" for p in PAESI] + [f"IR3TIB01{p}M156N" for p in PAESI] + [f"LRHUTTTT{p}M156S" for p in DISOCC]
    for n in nomi:
        r = prendi(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={n}&coed=2024-12-31", ua={"User-Agent": "curl/8.5.0"})
        d = pd.read_csv(io.StringIO(r.text), na_values=".", parse_dates=[0])
        d = d[d.iloc[:, 0] <= FINE].dropna()
        d.to_csv(DATI / f"fred_{n}.csv", index=False)
        time.sleep(1)
    print("fred", len(nomi), "serie")


def yahoo():
    for s in ["ZQ=F", "HG=F", "TIO=F", "^VIX", "^GSPC", "EWW", "EZA", "EPOL", "SPY"]:
        u = f"https://query1.finance.yahoo.com/v8/finance/chart/{requests.utils.quote(s)}?period1=946684800&period2=1735689600&interval=1d"
        j = prendi(u).json()["chart"]["result"][0]
        # la data si prende nel fuso della borsa, istante per istante: la differenza d'orario di oggi sposterebbe di un giorno le mezzanotti d'estate
        quando = pd.to_datetime(j["timestamp"], unit="s", utc=True).tz_convert(j["meta"]["exchangeTimezoneName"])
        d = pd.DataFrame({"giorno": quando.tz_localize(None).normalize(), "c": j["indicators"]["quote"][0]["close"]})
        if "adjclose" in j["indicators"]:
            d["adj"] = j["indicators"]["adjclose"][0]["adjclose"]
        d = d[d["giorno"] <= FINE].dropna().drop_duplicates("giorno", keep="last")
        nome = s.replace("=", "").replace("^", "")
        d.to_csv(DATI / f"yahoo_{nome}.csv", index=False)
        print(s, len(d), d["giorno"].min().date(), d["giorno"].max().date(), "adj" in d)
        time.sleep(3)


def cleveland():
    """Il nome del mese obiettivo sta in subcaption; la data di ogni valore è quella scritta dentro il valore (mese/giorno)."""
    righe = []
    for x in prendi("https://www.clevelandfed.org/-/media/files/webcharts/inflationnowcasting/nowcast_month.json").json():
        anno, mese = (int(v) for v in x["chart"]["subcaption"].split("-"))
        for serie in x["dataset"]:
            if serie["seriesname"] not in ("CPI Inflation", "Core CPI Inflation"):
                continue
            for e in serie["data"]:
                m = re.search(r"\{br\}(\d\d)/(\d\d)\{br\}", e.get("tooltext", ""))
                if not m or e.get("value") in (None, ""):
                    continue
                mm, gg = int(m.group(1)), int(m.group(2))
                data = pd.Timestamp(anno if mm >= mese else anno + 1, mm, gg)
                if data <= FINE:
                    righe.append((f"{anno}-{mese:02d}", serie["seriesname"], data, float(e["value"])))
    d = pd.DataFrame(righe, columns=["mese", "serie", "data", "valore"])
    d.to_csv(DATI / "cleveland.csv.gz", index=False)
    print("cleveland", len(d), d["data"].min().date(), d["data"].max().date())


def giappone():
    t = prendi("https://www.mof.go.jp/policy/international_policy/reference/itn_transactions_in_securities/week.csv").content.decode("cp932")
    righe = []
    for r in csv.reader(io.StringIO(t)):
        if not r:
            continue
        testo = unicodedata.normalize("NFKC", r[0]).replace(" ", "")
        m = re.match(r"(\d{4})\.(\d{1,2})\.(\d{1,2})[~〜]", testo)
        if not m:
            continue
        inizio = pd.Timestamp(*(int(v) for v in m.groups()))
        sabato = inizio + pd.Timedelta(days=6)
        if sabato <= FINE:
            num = [float(r[i].replace(",", "").strip()) for i in range(1, 8)]
            righe.append((sabato, num[2], num[5], num[6]))
    d = pd.DataFrame(righe, columns=["sabato", "azioni", "titoli_lunghi", "netto"])
    d.to_csv(DATI / "giappone.csv", index=False)
    assert (d["sabato"].dt.dayofweek == 5).all() and (d["sabato"].diff().dropna().dt.days == 7).all(), "settimane non continue"
    assert (d["azioni"] + d["titoli_lunghi"] - d["netto"]).abs().max() <= 2, "somma diversa dal subtotale"
    print("giappone", len(d), d["sabato"].min().date(), d["sabato"].max().date())


def norges():
    h = prendi("https://www.norges-bank.no/en/topics/statistics/foreign-exchange-transactions-daily/").text
    righe = []
    for r in re.findall(r"<tr.*?</tr>", re.findall(r"<table.*?</table>", h, re.S)[0], re.S):
        c = [re.sub(r"<[^>]+>", "", v).strip() for v in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, re.S)]
        if not c or not re.fullmatch(r"\d{4}", c[0]) or int(c[0]) > FINE.year:
            continue
        for mese, v in enumerate(c[1:13], 1):
            m = re.match(r"\s*([+\-−]?[\d ,]+)", v)
            if m:
                righe.append((int(c[0]), mese, float(m.group(1).replace("−", "-").replace(",", "").replace(" ", "")), int("*" in v)))
    d = pd.DataFrame(righe, columns=["anno", "mese", "q", "asterisco"]).sort_values(["anno", "mese"])
    d.to_csv(DATI / "norges.csv", index=False)
    print("norges", len(d), d["anno"].min(), d["anno"].max(), "asterischi", d[d.asterisco == 1][["anno", "mese"]].query("anno>=2016").values.tolist())


def conti_esteri():
    r = prendi("https://www.brookings.edu/wp-content/uploads/2026/11/EWN-dataset-October-23-2026.xlsx")
    wb = openpyxl.load_workbook(io.BytesIO(r.content), read_only=True)
    it = wb["Dataset"].iter_rows(values_only=True)
    h = list(next(it))
    i, j, k = h.index("country"), h.index("date"), h.index("net IIP excl gold / GDP domestic currency")
    righe = [(x[i], int(x[j]), x[k]) for x in it if x[j] is not None and int(x[j]) <= FINE.year]
    d = pd.DataFrame(righe, columns=["paese", "anno", "iip"])
    d.to_csv(DATI / "conti_esteri.csv.gz", index=False)
    print("conti esteri", len(d), d["anno"].max())


def bis():
    z = zipfile.ZipFile(io.BytesIO(prendi("https://data.bis.org/static/bulk/WS_LONG_CPI_csv_flat.zip").content))
    r = csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]), encoding="utf-8-sig"))
    h = next(r)
    i = {n.split(":")[0]: k for k, n in enumerate(h)}
    paesi = {"US", "XM", "GB", "JP", "CH", "AU", "NZ", "CA", "SE", "NO", "MX", "ZA", "PL", "HU", "CZ"}
    righe = []
    for x in r:
        p, t = x[i["REF_AREA"]].split(":")[0], x[i["TIME_PERIOD"]]
        if p in paesi and x[i["FREQ"]].startswith("M") and x[i["UNIT_MEASURE"]].startswith("628") and t <= "2024-12" and x[i["OBS_VALUE"]] not in ("", "NaN"):
            righe.append((p, t, float(x[i["OBS_VALUE"]])))
    d = pd.DataFrame(righe, columns=["paese", "mese", "indice"]).sort_values(["paese", "mese"])
    d.to_csv(DATI / "bis_cpi.csv.gz", index=False)
    print("bis", len(d), d["paese"].nunique(), d["mese"].max(), d.groupby("paese")["mese"].max().min())


def calendario():
    """Giorno = ora scritta (Teheran) più un'ora; si tolgono i giorni dopo il 31 dicembre 2024."""
    r = prendi("https://huggingface.co/datasets/Ehsanrs2/Forex_Factory_Calendar/resolve/main/forex_factory_cache.csv")
    d = pd.read_csv(io.BytesIO(r.content), dtype=str, keep_default_na=False)
    giorno = (pd.to_datetime(d["DateTime"].str[:19]) + pd.Timedelta(hours=1)).dt.normalize()
    d = d.assign(giorno=giorno)[giorno <= FINE]
    d[["giorno", "DateTime", "Currency", "Impact", "Event", "Actual", "Forecast", "Previous"]].to_csv(DATI / "calendario.csv.gz", index=False)
    print("calendario", len(d), d["giorno"].min().date(), d["giorno"].max().date())


if __name__ == "__main__":
    for nome in sys.argv[1:]:
        globals()[nome]()
