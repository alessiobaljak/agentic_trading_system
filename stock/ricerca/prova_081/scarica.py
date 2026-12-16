"""Prova 81: scarico dei 6 fondi CurrencyShares (Yahoo, agente «Mozilla/5.0», una richiesta per fondo, con i dividendi) e di FRED (con curl, una richiesta per serie):
sei tassi interbancari a 3 mesi, DTB3 e VIXCLS. Tutto tagliato al 31/12/2024 (vault). Se il file esiste non si riscarica.
    python3 -m stock.ricerca.prova_081.scarica
Salva in stock/ricerca/dati/: p81_yahoo_<S>.csv, p81_div_<S>.csv, p81_fred_<SERIE>.csv.
"""
from __future__ import annotations

import io
import subprocess

import pandas as pd
import requests

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI

FONDI = {"FXA": "AUD", "FXB": "GBP", "FXC": "CAD", "FXE": "EUR", "FXF": "CHF", "FXY": "JPY"}
TASSI = {"AUD": "IR3TIB01AUM156N", "GBP": "IR3TIB01GBM156N", "CAD": "IR3TIB01CAM156N", "EUR": "IR3TIB01EZM156N", "CHF": "IR3TIB01CHM156N", "JPY": "IR3TIB01JPM156N"}
ALTRE = ["DTB3", "VIXCLS"]
AGENTE = {"User-Agent": "Mozilla/5.0"}
URL_YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/{s}"
URL_FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&cosd=2005-01-01&coed=2024-12-31"


def _yahoo(s: str) -> tuple[pd.DataFrame, pd.Series]:
    p1 = int(pd.Timestamp("2006-01-01", tz="UTC").timestamp())
    p2 = int(pd.Timestamp("2025-01-01", tz="UTC").timestamp())
    r = requests.get(URL_YAHOO.format(s=s), params={"period1": p1, "period2": p2, "interval": "1d", "events": "div,splits"}, headers=AGENTE, timeout=60)
    r.raise_for_status()
    res = r.json()["chart"]["result"][0]
    q, adj = res["indicators"]["quote"][0], res["indicators"]["adjclose"][0]["adjclose"]
    tz = res["meta"]["exchangeTimezoneName"]
    ora = pd.to_datetime(res["timestamp"], unit="s", utc=True).tz_convert(tz).tz_localize(None).normalize()
    d = pd.DataFrame({"Open": q["open"], "High": q["high"], "Low": q["low"], "Close": q["close"], "AdjClose": adj, "Volume": q["volume"]}, index=ora)
    d.index.name = "Date"
    d = d[~d.index.duplicated()].dropna(subset=["Close"]).sort_index()
    dv = res.get("events", {}).get("dividends", {})
    div = pd.Series({pd.to_datetime(v["date"], unit="s", utc=True).tz_convert(tz).tz_localize(None).normalize(): v["amount"] for v in dv.values()}, dtype=float).sort_index()
    div.index.name = "Date"
    return d, div


def fondo(s: str) -> pd.DataFrame:
    f = DATI / f"p81_yahoo_{s}.csv"
    if not f.exists():
        d, div = _yahoo(s)
        d = vault.taglia(d); div = vault.taglia(div)
        vault.controlla_serie(d)
        d.to_csv(f)
        div.rename("dividendo").to_csv(DATI / f"p81_div_{s}.csv")
    d = vault.taglia(pd.read_csv(f, index_col=0, parse_dates=True)).sort_index()
    d["AdjOpen"] = d["Open"] * d["AdjClose"] / d["Close"]
    return d


def dividendi(s: str) -> pd.Series:
    fondo(s)
    d = pd.read_csv(DATI / f"p81_div_{s}.csv", index_col=0, parse_dates=True)
    return d["dividendo"] if len(d) else pd.Series(dtype=float)


def fred(s: str) -> pd.Series:
    f = DATI / f"p81_fred_{s}.csv"
    if not f.exists():
        out = subprocess.run(["curl", "-sS", "--fail", "-A", "Mozilla/5.0", "-m", "120", URL_FRED.format(s=s)], capture_output=True, text=True, check=True).stdout
        d = pd.read_csv(io.StringIO(out))
        d.columns = ["Date", s]
        d["Date"] = pd.to_datetime(d["Date"])
        d[s] = pd.to_numeric(d[s], errors="coerce")
        d = vault.taglia(d.set_index("Date").sort_index())
        vault.controlla_serie(d)
        d.to_csv(f)
    return pd.read_csv(f, index_col=0, parse_dates=True)[s]


if __name__ == "__main__":
    for s in FONDI:
        d = fondo(s)
        print(s, len(d), d.index[0].date(), d.index[-1].date(), "dividendi", len(dividendi(s)))
    for s in list(TASSI.values()) + ALTRE:
        x = fred(s)
        print(s, len(x), x.index[0].date(), x.index[-1].date(), "vuoti", int(x.isna().sum()))
