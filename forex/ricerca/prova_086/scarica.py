"""Scarica i motori della prova 86 e li taglia al 31 dicembre 2024 nella stessa riga in cui si leggono. L'originale non si salva.
  python3 -m forex.ricerca.prova_086.scarica yahoo|fondi|rendimenti|inglesi"""
import csv, io, json, re, sys, time, urllib.parse, urllib.request, zipfile
from pathlib import Path
import pandas as pd

D = Path("/home/user/agentic_trading_system/forex/ricerca/dati/p086")
FINE, INIZIO = pd.Timestamp("2024-12-31"), pd.Timestamp("2013-01-01")
UA = {"User-Agent": "Mozilla/5.0"}
YAHOO = "^GSPC BZ=F GC=F HG=F TIO=F ^TNX EEM ^N225 ^STOXX50E ^FTSE ^SSMI ^AXJO ^NZ50 ^GSPTSE".split()
FONDI = {"EWA": 239607, "EWC": 239615, "EWG": 239650, "EWI": 239664, "EWJ": 239665, "EWL": 239685, "EWN": 239671, "EWP": 239683, "EWQ": 239648, "EWU": 239690, "EZU": 239644, "ENZL": 239672}
ISHARES = "https://www.blackrock.com/varnish-api/blk-one01-product-data/product-data/api/v2/get-product-data?appType=PRODUCT_PAGE&appSubType=ISHARES&targetSite=us-ishares&locale=en_US&userType=individual&component=fundDownload&portfolioId="


def leggi(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "curl/8"} if "stlouisfed" in u else UA), timeout=90).read()


def salva(s, nome):
    s = s[(s.index >= INIZIO) & (s.index <= FINE)].sort_index(); s = s[~s.index.duplicated(keep="last")]
    s.to_csv(D / nome, index_label="giorno")
    print(nome, len(s), s.index.min().date(), s.index.max().date())


def yahoo():
    for s in YAHOO:
        u = "https://query1.finance.yahoo.com/v8/finance/chart/" + urllib.parse.quote(s) + "?period1=1356998400&period2=1735689599&interval=1d"
        j = json.loads(leggi(u))["chart"]["result"][0]
        # la data è quella del posto della borsa, con la sua ora legale di quel giorno
        g = pd.to_datetime(j["timestamp"], unit="s", utc=True).tz_convert(j["meta"]["exchangeTimezoneName"]).tz_localize(None).normalize()
        salva(pd.DataFrame({"c": j["indicators"]["quote"][0]["close"]}, index=g).dropna(), "y_" + s.replace("^", "").replace("=", "") + ".csv")
        time.sleep(2)


def trova(o, chiave):
    if isinstance(o, dict):
        if chiave in o: return o[chiave]
        for v in o.values():
            r = trova(v, chiave)
            if r is not None: return r
    return None


def data_fondo(x):
    return pd.to_datetime(str(x), format="%Y%m%d") if re.fullmatch(r"\d{8}", str(x)) else pd.to_datetime(x)


def fondi():
    for t, n in FONDI.items():
        j = json.loads(leggi(ISHARES + str(n)))
        p = trova(j, "historical")["dataPointsByNameMap"]
        col = {k: (p[k].get("values") or p[k].get("value") or p[k].get("formattedValue")) if isinstance(p[k], dict) else p[k] for k in ("asof", "nav", "sharesOutstanding")}
        col = {k: [x.get("raw", x.get("value")) if isinstance(x, dict) else x for x in v] for k, v in col.items()}
        x = pd.DataFrame({"nav": pd.to_numeric(col["nav"], errors="coerce"), "quote": pd.to_numeric(col["sharesOutstanding"], errors="coerce")},
                         index=pd.DatetimeIndex([data_fondo(a) for a in col["asof"]]))
        salva(x[x.index <= FINE], f"f_{t}.csv.gz"); time.sleep(2)


def serie(coppie):
    x = pd.Series({pd.Timestamp(a): float(v) for a, v in coppie}, dtype=float)
    return pd.DataFrame({"c": x})


def rendimenti():
    t = leggi("https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS2&cosd=2013-01-01&coed=2024-12-31").decode()
    salva(serie((r[0], r[1]) for r in list(csv.reader(io.StringIO(t)))[1:] if r[1] not in ("", ".") and r[0] <= "2024-12-31"), "r_USD.csv"); time.sleep(2)
    t = leggi("https://www.mof.go.jp/english/policy/jgbs/reference/interest_rate/historical/jgbcme_all.csv").decode("utf8", "ignore")
    righe = [(pd.Timestamp(r[0].replace("/", "-")), r[2]) for r in csv.reader(io.StringIO(t)) if len(r) > 3 and re.match(r"\d{4}/\d", r[0]) and int(r[0][:4]) <= 2024]
    salva(serie((a, v) for a, v in righe if v not in ("", "-")), "r_JPY.csv"); time.sleep(2)
    j = json.loads(leggi("https://www.bankofcanada.ca/valet/observations/BD.CDN.2YR.DQ.YLD/json?start_date=2013-01-01&end_date=2024-12-31"))
    salva(serie((x["d"], x["BD.CDN.2YR.DQ.YLD"]["v"]) for x in j["observations"] if x["d"] <= "2024-12-31" and x["BD.CDN.2YR.DQ.YLD"]["v"] != ""), "r_CAD.csv"); time.sleep(2)
    t = leggi("https://api.statistiken.bundesbank.de/rest/download/BBSIS/D.I.ZST.ZI.EUR.S1311.B.A604.R02XX.R.A.A._Z._Z.A?format=csv&lang=en").decode("utf8", "ignore")
    salva(serie((r[0], r[1]) for r in csv.reader(io.StringIO(t)) if len(r) > 1 and re.match(r"20\d\d-\d\d-\d\d$", r[0]) and r[0] <= "2024-12-31" and r[1] not in ("", ".")), "r_EUR.csv"); time.sleep(2)
    t = leggi("https://data.snb.ch/api/cube/rendoblid/data/csv/en?dimSel=D0(2J)&fromDate=2013-01-01&toDate=2024-12-31").decode("utf8", "ignore")
    salva(serie((r[0], r[2]) for r in csv.reader(io.StringIO(t), delimiter=";") if len(r) > 2 and re.match(r"20\d\d-\d\d-\d\d$", r[0]) and r[0] <= "2024-12-31" and r[2] != ""), "r_CHF.csv"); time.sleep(2)
    t = leggi("https://www.rba.gov.au/statistics/tables/csv/f2-data.csv").decode("utf8", "ignore")
    righe = list(csv.reader(io.StringIO(t)))
    print("intestazione AUD:", [r[:2] for r in righe if r and r[0] in ("Title", "Series ID")])
    salva(serie((pd.to_datetime(r[0], format="%d-%b-%Y"), r[1]) for r in righe if len(r) > 1 and re.match(r"\d\d-\w\w\w-(19|20[01]|202[0-4])", r[0]) and r[1] != ""), "r_AUD.csv")


def inglesi():
    z = zipfile.ZipFile(io.BytesIO(leggi("https://www.bankofengland.co.uk/-/media/boe/files/statistics/yield-curves/glcnominalddata.zip")))
    nomi = z.namelist(); print(nomi)
    usati = [n for n in nomi if re.search(r"(2005 to 2015|2016 to 2024)", n)]
    assert len(usati) == 2, usati
    import openpyxl
    out = []
    for n in usati:
        wb = openpyxl.load_workbook(io.BytesIO(z.read(n)), read_only=True, data_only=True)
        foglio = next(s for s in wb.sheetnames if "spot curve" in s.lower() and "short" not in s.lower())
        col = None
        for r in wb[foglio].iter_rows(values_only=True):
            if col is None:
                if r and isinstance(r[0], str) and r[0].strip().lower().startswith("years"):
                    col = next(i for i, v in enumerate(r) if isinstance(v, (int, float)) and abs(v - 2) < 1e-9)
                continue
            if r and hasattr(r[0], "year") and 2013 <= r[0].year <= 2024 and r[col] is not None: out.append((r[0], r[col]))
        wb.close()
    salva(serie(out), "r_GBP.csv")


if __name__ == "__main__":
    for passo in sys.argv[1:]: globals()[passo]()
