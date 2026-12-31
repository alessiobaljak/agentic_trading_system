"""Prova 283: quante sedute passano fra la data di regolamento e la pubblicazione. Legge solo le intestazioni (last-modified) dei file pubblici della FINRA
(i file caricati prima del 28/7/2023 sono stati ricaricati tutti insieme e non dicono nulla) e il calendario pubblico di oggi. Nessun rendimento."""
import html, re, time
from email.utils import parsedate_to_datetime
from pathlib import Path
import pandas as pd, requests

R = Path("/home/user/agentic_trading_system/stock/ricerca")
DIR = R / "dati/p283"
TESTA = {"User-Agent": "ricerca-azioni contatto@example.com"}

sedute = pd.DatetimeIndex(pd.read_csv(R / "dati/SPY.csv", parse_dates=["Date"]).Date)
date = sorted(pd.Timestamp(f.stem) for f in (DIR / "si").glob("*.parquet"))
righe = []
for d in date:
    if d < pd.Timestamp("2023-07-20"): continue
    time.sleep(1.05)
    r = requests.head(f"https://cdn.finra.org/equity/otcmarket/biweekly/shrt{d:%Y%m%d}.csv", headers=TESTA, timeout=60)
    lm = r.headers.get("last-modified") if r.status_code == 200 else None
    if lm:
        p = pd.Timestamp(parsedate_to_datetime(lm)).tz_convert("America/New_York")
        g = p.normalize().tz_localize(None)
        n = int(((sedute > d) & (sedute <= g)).sum()) if g <= sedute[-1] else int(len(pd.bdate_range(d, g)) - 1)
        righe.append(dict(regolamento=d.date(), modificato=str(p)[:16], sedute=n, fonte="file"))
    else:
        righe.append(dict(regolamento=d.date(), modificato=None, sedute=None, fonte=f"risposta {r.status_code}"))

# calendario pubblico della FINRA di oggi (2026 e 2027): stessa regola di pubblicazione, anni diversi
time.sleep(1.05)
t = requests.get("https://www.finra.org/filing-reporting/regulatory-filing-systems/short-interest", headers=TESTA, timeout=60).text
feste = pd.to_datetime(["2026-11-26", "2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18", "2027-07-05", "2027-09-06",
                        "2027-11-25", "2027-12-24"])
cal = []
for anno, tb in zip((2026, 2027), re.findall(r"<table.*?</table>", t, flags=re.S)):
    for tr in re.findall(r"<tr.*?</tr>", tb, flags=re.S)[1:]:
        c = [html.unescape(re.sub(r"<[^>]+>", "", x)).strip() for x in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", tr, flags=re.S)]
        a, b = (re.match(r"([A-Za-z]+)\s*(\d+)", c[i]) for i in (0, 2))
        u = pd.Timestamp(f"{a[1]} {a[2]} {anno}"); v = pd.Timestamp(f"{b[1]} {b[2]} {anno}")
        if v < u: v += pd.DateOffset(years=1)
        cal.append(len([x for x in pd.bdate_range(u, v)[1:] if x not in feste]))
d = pd.DataFrame(righe); d.to_csv(DIR / "ritardo_pubblicazione.csv", index=False)
x = d.sedute.dropna()
print("file con data:", len(x), "sedute min/mediana/max:", x.min(), x.median(), x.max(), "oltre 11:", int((x > 11).sum()))
print(d[d.sedute > 11].to_string(index=False)[:900])
print("calendario 2026-2027: date", len(cal), "sedute min/max:", min(cal), max(cal))
