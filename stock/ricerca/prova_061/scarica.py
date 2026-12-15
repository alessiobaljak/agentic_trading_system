"""Prova 61: scarico Yahoo dei 5 fondi (TLT, GLD, DBC, UUP, SHY), giornaliero, 2007-01-03 / 2024-12-31 (vault), e FRED (DFF, DTB3).
Salva in stock/ricerca/dati/p61_yahoo_<SIMBOLO>.csv e p61_fred_<SERIE>.csv. Una richiesta per serie; se il file esiste non si riscarica.
    python3 -m stock.ricerca.prova_061.scarica
Yahoo con agente «Mozilla/5.0» (richiesta diretta alla pagina dei grafici, come da brief); prezzi con `Close` grezzo e `AdjClose` corretto per i dividendi.
"""
from __future__ import annotations

import io

import pandas as pd
import requests

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI

FONDI = ["TLT", "GLD", "DBC", "UUP"]      # le 4 classi della gamba
CONFRONTO = ["SHY"]                        # solo per il confronto
INIZIO, FINE = "2007-01-03", "2024-12-31"
AGENTE = {"User-Agent": "Mozilla/5.0"}
URL_YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/{s}"
URL_FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&cosd=2006-01-01&coed=2024-12-31"


def _yahoo(s: str) -> pd.DataFrame:
    p1 = int(pd.Timestamp("2007-01-02", tz="UTC").timestamp())
    p2 = int(pd.Timestamp("2025-01-01", tz="UTC").timestamp())
    r = requests.get(URL_YAHOO.format(s=s), params={"period1": p1, "period2": p2, "interval": "1d", "events": "div,splits"}, headers=AGENTE, timeout=60)
    r.raise_for_status()
    res = r.json()["chart"]["result"][0]
    q, adj = res["indicators"]["quote"][0], res["indicators"]["adjclose"][0]["adjclose"]
    ora = pd.to_datetime(res["timestamp"], unit="s", utc=True).tz_convert(res["meta"]["exchangeTimezoneName"]).tz_localize(None).normalize()
    d = pd.DataFrame({"Open": q["open"], "High": q["high"], "Low": q["low"], "Close": q["close"], "AdjClose": adj, "Volume": q["volume"]}, index=ora)
    d.index.name = "Date"
    return d[~d.index.duplicated()].dropna(subset=["Close"]).sort_index()


def fondo(s: str) -> pd.DataFrame:
    f = DATI / f"p61_yahoo_{s}.csv"
    if not f.exists():
        d = vault.taglia(_yahoo(s))
        vault.controlla_serie(d)
        d.to_csv(f)
    d = vault.taglia(pd.read_csv(f, index_col=0, parse_dates=True)).sort_index()
    d["AdjOpen"] = d["Open"] * d["AdjClose"] / d["Close"]
    return d


def fred(s: str) -> pd.Series:
    f = DATI / f"p61_fred_{s}.csv"
    if not f.exists():
        r = requests.get(URL_FRED.format(s=s), timeout=120)
        r.raise_for_status()
        d = pd.read_csv(io.StringIO(r.text))
        d.columns = ["Date", s]
        d["Date"] = pd.to_datetime(d["Date"])
        d[s] = pd.to_numeric(d[s], errors="coerce")
        d = vault.taglia(d.set_index("Date").sort_index())
        vault.controlla_serie(d)
        d.to_csv(f)
    return pd.read_csv(f, index_col=0, parse_dates=True)[s]


if __name__ == "__main__":
    for s in FONDI + CONFRONTO:
        d = fondo(s)
        print(s, len(d), d.index[0].date(), d.index[-1].date(), "aperture vuote", int((d["Open"] <= 0).sum() + d["Open"].isna().sum()))
    for s in ("DFF", "DTB3"):
        x = fred(s)
        print(s, len(x), x.index[0].date(), x.index[-1].date(), "vuoti", int(x.isna().sum()))
