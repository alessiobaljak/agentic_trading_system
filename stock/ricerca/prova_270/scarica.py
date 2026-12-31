"""Prova 270: scarica la tavola di impiego della BEA e i prezzi Yahoo dei 24 fondi e dello SPY, con data di fine 31/12/2024.
I dati vanno solo in stock/ricerca/dati/p270/. Non calcola nessun rendimento."""
import io
import json
import time
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p270")
BEA = "https://apps.bea.gov/industry/iTables%20Static%20Files/AllTablesSUP.zip"
XLSX = "Use_Tables_Supply-Use_Framework_1997-2023_Summary.xlsx"
FONDI = "MOO XOP XME OIH XLU ITB SMH XLI CARZ ITA PBJ XLB XLE XRT IYT IGV IYZ XLK KBE IAI KIE IYR IHF PEJ".split()
INIZIO = int(pd.Timestamp("2014-12-01", tz="UTC").timestamp())
FINE = int(pd.Timestamp("2025-01-01", tz="UTC").timestamp())     # escluso: ultimo giorno 31/12/2024


def leggi(url):
    r = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(r, timeout=90).read()


def yahoo(simbolo):
    j = json.loads(leggi(f"https://query1.finance.yahoo.com/v8/finance/chart/{simbolo}?period1={INIZIO}&period2={FINE}"
                         "&interval=1d&events=div%2Csplits"))["chart"]["result"][0]
    q = j["indicators"]["quote"][0]
    d = pd.DataFrame({"Open": q["open"], "Close": q["close"], "Volume": q["volume"],
                      "Adj": j["indicators"]["adjclose"][0]["adjclose"]},
                     index=pd.to_datetime(j["timestamp"], unit="s", utc=True).tz_convert("America/New_York").strftime("%Y-%m-%d"))
    d.index.name = "data"
    frazionamenti = [[pd.Timestamp(e["date"], unit="s", tz="UTC").strftime("%Y-%m-%d"), e["numerator"] / e["denominator"]]
                     for e in j.get("events", {}).get("splits", {}).values()]
    return d[d.index <= "2024-12-31"], [f for f in frazionamenti if f[0] <= "2024-12-31"]


if __name__ == "__main__":
    DATI.mkdir(parents=True, exist_ok=True)
    if not (DATI / XLSX).exists():
        z = zipfile.ZipFile(io.BytesIO(leggi(BEA)))
        nome = [n for n in z.namelist() if n.endswith(XLSX)]
        (DATI / XLSX).write_bytes(z.read(nome[0]))
    tutti = {}
    for s in FONDI + ["SPY"]:
        d, f = yahoo(s)
        d.to_csv(DATI / f"yahoo_{s}.csv")
        tutti[s] = f
        time.sleep(0.5)
    (DATI / "frazionamenti.json").write_text(json.dumps(tutti))
    print("fatto", round(sum(p.stat().st_size for p in DATI.iterdir()) / 1e6, 1), "MB")
    print("frazionamenti fino al 2024:", {k: v for k, v in tutti.items() if v})
