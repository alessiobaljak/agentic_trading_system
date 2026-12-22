"""Prova 141: scarico (solo sviluppo, niente dopo il 31/12/2024). Alpaca (raw e all) e operazioni societarie 2016-2024; Yahoo per il
controllo e per i controlli lunghi (fondi comuni AQMIX, PQTIX e SPY/SSO dal 2009). Le chiavi di Alpaca le mette il proxy.
Lancio dalla radice: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_141.scarica"""
import json
import time
from pathlib import Path

import pandas as pd
import requests

from stock.ricerca import vault

QUI = Path(__file__).resolve().parent
DATI = QUI / "dati"
BORSA = ["SPY", "SSO", "UPRO", "DBMF", "GLD", "BTAL"]
COMUNI = ["AQMIX", "PQTIX"]
FINE = "2024-12-31"


def get(url, par):
    for t in range(20):
        r = requests.get(url, params=par, timeout=90)
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(3 + t); continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError("troppi tentativi " + url)


def alpaca(s, agg):
    f = DATI / f"alpaca_{s}_{agg}.csv"
    if f.exists():
        return
    righe, pagina = [], None
    while True:
        par = {"symbols": s, "timeframe": "1Day", "start": "2016-01-01", "end": FINE, "limit": 10000, "adjustment": agg, "feed": "sip"}
        if pagina:
            par["page_token"] = pagina
        j = get("https://data.alpaca.markets/v2/stocks/bars", par)
        righe += [(b["t"][:10], b["o"], b["h"], b["l"], b["c"], b["v"]) for b in (j.get("bars") or {}).get(s, [])]
        pagina = j.get("next_page_token")
        if not pagina:
            break
    d = pd.DataFrame(righe, columns=["data", "Open", "High", "Low", "Close", "Volume"]).set_index("data")
    d.index = pd.to_datetime(d.index)
    vault.controlla_serie(d)
    d.to_csv(f, index_label="data")


def operazioni():
    f = DATI / "operazioni.json"
    if f.exists():
        return
    out, pagina = {}, None
    while True:
        par = {"symbols": ",".join(BORSA), "types": "cash_dividend,forward_split,reverse_split", "start": "2016-01-01", "end": FINE, "limit": 1000}
        if pagina:
            par["page_token"] = pagina
        j = get("https://data.alpaca.markets/v1/corporate-actions", par)
        for k, v in (j.get("corporate_actions") or {}).items():
            out.setdefault(k, []).extend(v)
        pagina = j.get("next_page_token")
        if not pagina:
            break
    f.write_text(json.dumps(out))


def yahoo(s):
    f = DATI / f"yahoo_{s}.csv"
    if f.exists():
        return
    import yfinance as yf
    d = None
    for _ in range(4):
        d = yf.Ticker(s).history(start="2009-12-01", end="2025-01-01", auto_adjust=False, actions=True)
        if d is not None and len(d):
            break
        time.sleep(3)
    d.index = pd.DatetimeIndex(d.index).tz_localize(None).normalize()
    d = vault.taglia(d.rename(columns={"Adj Close": "AdjClose"}))
    assert len(d), s
    d.to_csv(f, index_label="data")


if __name__ == "__main__":
    DATI.mkdir(exist_ok=True)
    for s in BORSA:
        for agg in ("raw", "all"):
            alpaca(s, agg)
    operazioni()
    for s in BORSA + COMUNI:
        yahoo(s)
    for f in sorted(DATI.glob("*.csv")):
        d = pd.read_csv(f, index_col=0, parse_dates=True)
        print(f.name, len(d), d.index.min().date(), d.index.max().date())
