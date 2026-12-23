"""Prova 158: scarico dei dati. Solo periodo di sviluppo (niente dopo il 31/12/2024), in dati/ (escluso dal salvataggio).
Yahoo (prezzi, prezzi aggiustati, distribuzioni) 2002-2024; Alpaca 2016-2024 giornaliero (all, raw); DTB3 di FRED.
Le chiavi di Alpaca le mette il proxy. Lancio dalla radice: python3 -m stock.ricerca.prova_158.scarica"""
import time
from pathlib import Path

import pandas as pd
import requests

from stock.ricerca import vault

QUI = Path(__file__).resolve().parent
DATI = QUI / "dati"
FONDI = ["LQD", "MUB", "MBB", "TIP", "PFF", "IEF", "SPY"]
BARRE = "https://data.alpaca.markets/v2/stocks/bars"


def get(url, par):
    for t in range(8):
        try:
            r = requests.get(url, params=par, timeout=30)
        except requests.RequestException:
            time.sleep(3); continue
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(3 + t); continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError("troppi tentativi " + url)


def barre(s, agg):
    par = {"symbols": s, "timeframe": "1Day", "start": "2016-01-01", "end": "2024-12-31T23:00:00-05:00", "limit": 10000,
           "adjustment": agg, "feed": "sip"}
    while True:
        j = get(BARRE, par)
        yield from (j.get("bars") or {}).get(s, [])
        if not j.get("next_page_token"):
            return
        par = dict(par, page_token=j["next_page_token"])


def salva(d, f):
    vault.controlla_serie(d)
    d.to_csv(f, index_label="data")


def yahoo(s):
    f = DATI / f"yahoo_{s}.csv"
    if f.exists():
        return
    import yfinance as yf
    d = yf.Ticker(s).history(start="2002-01-01", end="2025-01-01", auto_adjust=False, actions=True, timeout=30)
    assert len(d), s
    d.index = pd.DatetimeIndex(d.index).tz_localize(None).normalize()
    salva(vault.taglia(d.rename(columns={"Adj Close": "AdjClose"})), f)


def alpaca(s):
    for agg in ("raw", "all"):
        f = DATI / f"alpaca_{s}_{agg}.csv"
        if not f.exists():
            d = pd.DataFrame([(b["t"][:10], b["o"], b["c"], b["v"]) for b in barre(s, agg)], columns=["data", "Open", "Close", "Volume"])
            d = d.set_index("data"); d.index = pd.to_datetime(d.index)
            salva(d, f)


def fred():
    """DTB3 1996-2024 gia' scaricato dalla prova 135 (tagliato di nuovo al 2024)."""
    f = DATI / "fred_DTB3.csv"
    if not f.exists():
        d = pd.read_csv(QUI.parent / "prova_135" / "dati" / "fred_DTB3_1996.csv", index_col=0, parse_dates=True)
        salva(vault.taglia(d), f)


if __name__ == "__main__":
    DATI.mkdir(exist_ok=True)
    fred()
    for s in FONDI:
        yahoo(s); alpaca(s)
    for f in sorted(DATI.glob("*.csv")):
        d = pd.read_csv(f)
        print(f.name, len(d), str(d.iloc[0, 0])[:10], str(d.iloc[-1, 0])[:10])
