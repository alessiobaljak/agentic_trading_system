"""Prova 73: scarico Yahoo dei 20 fondi (2007-01-01 / 2024-12-31 come da regole) e FRED (DFF, DTB3) in prova_073/dati/.
    python3 -m stock.ricerca.prova_073.scarica
Una richiesta al secondo; se il file esiste non si riscarica. Yahoo con agente «Mozilla/5.0»; FRED con requests, se rifiutato con curl.
"""
from __future__ import annotations

import io
import subprocess
import time
from pathlib import Path

import pandas as pd
import requests

from stock.ricerca import vault

QUI = Path(__file__).resolve().parent
DATI = QUI / "dati"
CLASSI = {"obbligazioni": ["SHY", "IEF", "TLT", "LQD", "HYG", "TIP", "EMB"], "valute": ["UUP", "FXE", "FXY", "FXA"], "immobiliare": ["VNQ"],
          "borse_estere": ["EFA", "EEM"], "materie_prime": ["GLD", "SLV", "DBC", "DBA", "DBE", "DBB"]}
FONDI = [f for c in CLASSI.values() for f in c]
CLASSE_DI = {f: c for c, fs in CLASSI.items() for f in fs}
PERIOD1, PERIOD2 = 1167609600, 1735603200
AGENTE = {"User-Agent": "Mozilla/5.0"}
URL_YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/{s}"
URL_FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&cosd=2006-01-01&coed=2024-12-31"


def _yahoo(s: str) -> pd.DataFrame:
    r = requests.get(URL_YAHOO.format(s=s), params={"period1": PERIOD1, "period2": PERIOD2, "interval": "1d", "events": "div,splits"}, headers=AGENTE, timeout=60)
    r.raise_for_status()
    res = r.json()["chart"]["result"][0]
    q, adj = res["indicators"]["quote"][0], res["indicators"]["adjclose"][0]["adjclose"]
    ora = pd.to_datetime(res["timestamp"], unit="s", utc=True).tz_convert(res["meta"]["exchangeTimezoneName"]).tz_localize(None).normalize()
    d = pd.DataFrame({"Open": q["open"], "High": q["high"], "Low": q["low"], "Close": q["close"], "AdjClose": adj, "Volume": q["volume"]}, index=ora)
    d.index.name = "Date"
    return d[~d.index.duplicated()].dropna(subset=["Close"]).sort_index()


def fondo(s: str) -> pd.DataFrame:
    f = DATI / f"yahoo_{s}.csv"
    if not f.exists():
        DATI.mkdir(exist_ok=True)
        d = vault.taglia(_yahoo(s))
        vault.controlla_serie(d, prova=73)
        d.to_csv(f)
        time.sleep(1.0)
    d = vault.taglia(pd.read_csv(f, index_col=0, parse_dates=True)).sort_index()
    d["AdjOpen"] = d["Open"] * d["AdjClose"] / d["Close"]
    return d


def fred(s: str) -> pd.Series:
    f = DATI / f"fred_{s}.csv"
    if not f.exists():
        DATI.mkdir(exist_ok=True)
        url = URL_FRED.format(s=s)
        try:
            r = requests.get(url, timeout=120); r.raise_for_status(); testo = r.text
        except Exception:
            testo = subprocess.run(["curl", "-sS", "-L", "--max-time", "120", url], capture_output=True, text=True, check=True).stdout
        d = pd.read_csv(io.StringIO(testo))
        d.columns = ["Date", s]
        d["Date"] = pd.to_datetime(d["Date"])
        d[s] = pd.to_numeric(d[s], errors="coerce")
        d = vault.taglia(d.set_index("Date").sort_index())
        vault.controlla_serie(d, prova=73)
        d.to_csv(f)
    return pd.read_csv(f, index_col=0, parse_dates=True)[s]


if __name__ == "__main__":
    for s in FONDI:
        d = fondo(s)
        print(s, len(d), d.index[0].date(), d.index[-1].date())
    for s in ("DFF", "DTB3"):
        x = fred(s)
        print(s, len(x), x.index[0].date(), x.index[-1].date(), "vuoti", int(x.isna().sum()))
