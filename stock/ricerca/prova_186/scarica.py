"""Prova 186: scarico dei dati, niente dopo il 31/12/2024. Uso: python3 -m stock.ricerca.prova_186.scarica"""
import io
import time
from pathlib import Path

import pandas as pd
import requests

from stock.ricerca import vault

QUI = Path(__file__).resolve().parent
DATI = QUI / "dati"
FONDI = ["VTIP", "VGSH", "STIP", "SHY", "TIP", "IEF", "SPY"]
_u = [0.0]


def prendi(url, par=None, passo=3.1, tentativi=20):
    for t in range(tentativi):
        att = passo - (time.time() - _u[0])
        if att > 0:
            time.sleep(att)
        _u[0] = time.time()
        try:
            r = requests.get(url, params=par, timeout=60)
        except requests.RequestException:
            time.sleep(3); continue
        if r.status_code == 200:
            return r
        time.sleep(30 if r.status_code == 429 else 4)
    raise RuntimeError("troppi tentativi " + url)


def pagine(url, par):
    while True:
        j = prendi(url, par).json()
        yield j
        if not j.get("next_page_token"):
            return
        par = dict(par, page_token=j["next_page_token"])


def alpaca(s):
    for agg in ("raw", "all"):
        f = DATI / f"barre_{s}_{agg}.csv"
        if not f.exists():
            par = {"symbols": s, "timeframe": "1Day", "start": "2016-01-01", "end": "2024-12-31T23:00:00-05:00", "limit": 10000,
                   "adjustment": agg, "feed": "sip"}
            R = [(b["t"][:10], b["c"]) for j in pagine("https://data.alpaca.markets/v2/stocks/bars", par) for b in j["bars"][s]]
            d = pd.DataFrame(R, columns=["g", "c"]); vault.controlla_serie(pd.DatetimeIndex(d.g)); d.to_csv(f, index=False)
    f = DATI / f"aste_{s}.csv"
    if not f.exists():
        par = {"symbols": s, "start": "2016-01-01", "end": "2024-12-31T23:59:00Z", "limit": 10000, "feed": "sip"}
        R = []
        for j in pagine("https://data.alpaca.markets/v2/stocks/auctions", par):
            for r in j["auctions"].get(s, []):
                c = [x for x in (r.get("c") or []) if x["t"][:10] == r["d"] and x.get("p", 0) > 0]
                if c:
                    R.append((r["d"], max(c, key=lambda z: z.get("s", 0))["p"]))
        d = pd.DataFrame(R, columns=["g", "asta"]); vault.controlla_serie(pd.DatetimeIndex(d.g)); d.to_csv(f, index=False)


def yahoo(s):
    f = DATI / f"yahoo_{s}.csv"
    if f.exists():
        return
    import yfinance as yf
    d = yf.Ticker(s).history(start="2016-01-01", end="2025-01-01", auto_adjust=False)
    d.index = pd.DatetimeIndex(d.index).tz_localize(None).normalize()
    d = vault.taglia(d)
    d[["Close", "Adj Close"]].to_csv(f, index_label="g")


def t5yie():
    f = DATI / "T5YIE.csv"
    if f.exists():
        return
    r = prendi("https://fred.stlouisfed.org/graph/fredgraph.csv?id=T5YIE&cosd=2015-06-01&coed=2024-12-31", passo=1)
    d = pd.read_csv(io.StringIO(r.text)); d.columns = ["g", "v"]
    vault.controlla_serie(pd.DatetimeIndex(d.g)); d.to_csv(f, index=False)


def cpi(decisioni):
    """Per ogni giorno di decisione: la serie CPIAUCNS com'era il giorno di calendario prima (ALFRED)."""
    f = DATI / "cpi_versioni.csv"
    fatti = pd.read_csv(f) if f.exists() else pd.DataFrame(columns=["decisione", "versione", "mese", "cpi"])
    for g in decisioni:
        if str(g.date()) in set(fatti.decisione):
            continue
        v = (g - pd.Timedelta(days=1)).date()
        r = prendi(f"https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=CPIAUCNS&vintage_date={v}&cosd=2015-01-01&coed=2024-12-31", passo=1)
        d = pd.read_csv(io.StringIO(r.text))
        assert d.shape[1] == 2 and d.columns[1].endswith(str(v).replace("-", "")), (d.columns.tolist(), v)
        d.columns = ["mese", "cpi"]
        d = d.tail(8).assign(decisione=str(g.date()), versione=str(v))[["decisione", "versione", "mese", "cpi"]]
        fatti = d if not len(fatti) else pd.concat([fatti, d])
        fatti.to_csv(f, index=False)


def decisioni():
    cal = pd.DatetimeIndex(pd.read_csv(DATI / "barre_SPY_raw.csv").g)
    s = cal.to_series()
    d = s.groupby(cal.to_period("M")).first()
    return [x for x in d if x >= pd.Timestamp("2016-02-01")]


if __name__ == "__main__":
    DATI.mkdir(exist_ok=True)
    for s in FONDI:
        alpaca(s); print("alpaca", s, flush=True)
    for s in FONDI:
        yahoo(s)
    t5yie(); print("t5yie", flush=True)
    cpi(decisioni()); print("fatto", flush=True)
