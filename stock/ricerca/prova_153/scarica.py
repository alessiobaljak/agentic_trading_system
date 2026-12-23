"""Prova 153: scarico dei dati che mancano. Solo periodo di sviluppo (niente dopo il 31/12/2024), in dati/.
Yahoo TYD; FRED DTB3 2002-2024; Alpaca 2016-2024 giornaliero (all, raw) di SPY IEF TLT TYD e prezzo delle 15:40 (barre da 5 minuti).
Le chiavi di Alpaca le mette il proxy. Lancio: python3 -m stock.ricerca.prova_153.scarica"""
import io
import time
from pathlib import Path

import pandas as pd
import requests

from stock.ricerca import vault

QUI = Path(__file__).resolve().parent
DATI = QUI / "dati"
FONDI = ["SPY", "IEF", "TLT", "TYD"]
FINE = "2024-12-31"
BARRE = "https://data.alpaca.markets/v2/stocks/bars"


def get(url, par):
    for t in range(40):
        try:
            r = requests.get(url, params=par, timeout=90)
        except requests.RequestException:
            time.sleep(3); continue
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(3 + min(t, 10)); continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError("troppi tentativi " + url)


def barre(s, intervallo, agg):
    par = {"symbols": s, "timeframe": intervallo, "start": "2016-01-01", "end": "2024-12-31T23:00:00-05:00", "limit": 10000,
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


def yahoo_tyd():
    f = DATI / "yahoo_TYD.csv"
    if f.exists():
        return
    import yfinance as yf
    d = yf.Ticker("TYD").history(start="2009-01-01", end="2025-01-01", auto_adjust=False, actions=True)
    assert len(d)
    d.index = pd.DatetimeIndex(d.index).tz_localize(None).normalize()
    salva(vault.taglia(d.rename(columns={"Adj Close": "AdjClose"})), f)


def fred():
    """DTB3 1996-2024 gia' scaricato dalla prova 135 (lo scarico diretto con requests e' caduto): se manca si riprova FRED."""
    f = DATI / "fred_DTB3.csv"
    if f.exists():
        return
    fonte = QUI.parent / "prova_135" / "dati" / "fred_DTB3_1996.csv"
    if fonte.exists():
        d = pd.read_csv(fonte, index_col=0, parse_dates=True)
    else:
        r = requests.get("https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3&cosd=2002-01-01&coed=2024-12-31", timeout=60,
                         headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        d = pd.read_csv(io.StringIO(r.text), index_col=0, parse_dates=True)
    salva(d, f)


def alpaca(s):
    for agg in ("raw", "all"):
        f = DATI / f"alpaca_{s}_{agg}.csv"
        if not f.exists():
            d = pd.DataFrame([(b["t"][:10], b["o"], b["c"], b["v"]) for b in barre(s, "1Day", agg)], columns=["data", "Open", "Close", "Volume"])
            d = d.set_index("data"); d.index = pd.to_datetime(d.index)
            salva(d, f)


def alle_1540():
    """Ultima barra da 5 minuti che finisce fra 40 e 20 minuti prima della chiusura (15:40; 12:40 a orario ridotto)."""
    f = DATI / "alpaca_1540.csv"
    if f.exists():
        return
    cal = get("https://paper-api.alpaca.markets/v2/calendar", {"start": "2016-01-01", "end": FINE})
    chiude = {g["date"]: pd.Timestamp(f"{g['date']} {g['close']}", tz="America/New_York") for g in cal}
    righe = []
    for s in FONDI:
        ultime = {}
        for b in barre(s, "5Min", "raw"):
            t = pd.Timestamp(b["t"]).tz_convert("America/New_York")
            g = t.strftime("%Y-%m-%d")
            c = chiude.get(g)
            if c is not None and c - pd.Timedelta(minutes=45) <= t <= c - pd.Timedelta(minutes=25):
                ultime[g] = (g, s, t.strftime("%H:%M"), b["c"])
        righe += list(ultime.values())
        print(s, len(ultime))
    d = pd.DataFrame(righe, columns=["data", "simbolo", "ora_barra", "prezzo"])
    d.index = pd.to_datetime(d["data"])
    vault.controlla_serie(d)
    d.to_csv(f, index=False)


if __name__ == "__main__":
    DATI.mkdir(exist_ok=True)
    yahoo_tyd(); fred()
    for s in FONDI:
        alpaca(s)
    alle_1540()
    for f in sorted(DATI.glob("*.csv")):
        d = pd.read_csv(f)
        print(f.name, len(d), str(d.iloc[0, 0])[:10], str(d.iloc[-1, 0])[:10])
