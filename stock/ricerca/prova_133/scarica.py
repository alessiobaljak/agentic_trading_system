"""Prova 133: scarica i giornalieri (Yahoo dal 2015 per la finestra di 63 giorni; Alpaca dal 2016, aggiustati e grezzi), tutti tagliati al
31/12/2024, in prova_133/dati/. Lanciare dalla radice: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_133.scarica"""
from pathlib import Path
import time

import pandas as pd
import requests
import yfinance as yf

from stock.ricerca import vault

DATI = Path(__file__).parent / "dati"
SIMBOLI = ["UNG", "UNL", "USO", "USL", "SPY"]


def yahoo(s):
    f = DATI / f"yahoo_{s}.csv"
    if not f.exists():
        d = yf.download(s, start="2015-01-01", end="2025-01-01", progress=False, auto_adjust=False, actions=True)
        if isinstance(d.columns, pd.MultiIndex):
            d.columns = d.columns.get_level_values(0)
        d = d.rename(columns={"Adj Close": "AdjClose"})
        d.index = pd.DatetimeIndex(d.index).tz_localize(None)
        vault.taglia(d).to_csv(f)
    d = pd.read_csv(f, index_col=0, parse_dates=True)
    vault.controlla_serie(d)
    return d


def alpaca(s, agg):
    f = DATI / f"alpaca_{s}_{agg}.csv"
    if not f.exists():
        righe, pagina = [], None
        while True:
            par = {"symbols": s, "timeframe": "1Day", "start": "2016-01-01", "end": "2025-01-01", "limit": 10000, "adjustment": agg, "feed": "sip"}
            if pagina:
                par["page_token"] = pagina
            r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=60)
            if r.status_code == 429:
                time.sleep(3)
                continue
            r.raise_for_status()
            j = r.json()
            righe += j.get("bars", {}).get(s, [])
            pagina = j.get("next_page_token")
            if not pagina:
                break
        d = pd.DataFrame(righe).rename(columns={"o": "Open", "h": "High", "l": "Low", "c": "Close", "v": "Volume"})
        d.index = pd.to_datetime(d.pop("t"), utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
        d.index.name = "Date"
        vault.taglia(d).to_csv(f)
    d = pd.read_csv(f, index_col=0, parse_dates=True)
    vault.controlla_serie(d)
    return d


if __name__ == "__main__":
    DATI.mkdir(exist_ok=True)
    for s in SIMBOLI:
        d = yahoo(s)
        print(s, "yahoo", len(d), d.index[0].date(), d.index[-1].date())
        for agg in ("all", "raw"):
            try:
                a = alpaca(s, agg)
                print(s, "alpaca", agg, len(a), a.index[0].date(), a.index[-1].date())
            except Exception as e:
                print(s, "alpaca", agg, "errore", repr(e)[:100])
