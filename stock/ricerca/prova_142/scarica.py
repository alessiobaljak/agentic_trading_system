"""Prova 142: scarico. Sviluppo (dati/, niente dopo il 31/12/2024): Yahoo dal 2009, Alpaca giornaliero (all, raw) e operazioni 2016-2024,
prezzo delle 15:45 dalle barre da 15 minuti. Con --chiuso (solo dopo vault.segna_apertura(142)): Yahoo fino all'11/12/2026 in dati_chiuso/.
Le chiavi di Alpaca le mette il proxy. Lancio dalla radice: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_142.scarica"""
import json
import sys
import time
from pathlib import Path

import pandas as pd
import requests

from stock.ricerca import vault

QUI = Path(__file__).resolve().parent
DATI, CHIUSO = QUI / "dati", QUI / "dati_chiuso"
FONDI = ["SPY", "QQQ", "TQQQ", "SPXL", "TECL", "SQQQ", "UVXY", "TLT", "XLK", "PSQ"]
SEGNALE_1545 = ["SPY", "TQQQ", "SPXL", "SQQQ", "TLT"]
FINE = "2024-12-31"
FINE_CHIUSO = "2026-12-11"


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


def pagine(url, par, chiave):
    pagina = None
    while True:
        p = dict(par, **({"page_token": pagina} if pagina else {}))
        j = get(url, p)
        yield j.get(chiave) or {}
        pagina = j.get("next_page_token")
        if not pagina:
            break


def alpaca(s, agg):
    f = DATI / f"alpaca_{s}_{agg}.csv"
    if f.exists():
        return
    par = {"symbols": s, "timeframe": "1Day", "start": "2016-01-01", "end": FINE, "limit": 10000, "adjustment": agg, "feed": "sip"}
    righe = [(b["t"][:10], b["o"], b["h"], b["l"], b["c"], b["v"]) for j in pagine("https://data.alpaca.markets/v2/stocks/bars", par, "bars")
             for b in j.get(s, [])]
    d = pd.DataFrame(righe, columns=["data", "Open", "High", "Low", "Close", "Volume"]).set_index("data")
    d.index = pd.to_datetime(d.index)
    vault.controlla_serie(d)
    d.to_csv(f, index_label="data")


def operazioni():
    f = DATI / "operazioni.json"
    if f.exists():
        return
    par = {"symbols": ",".join(FONDI), "types": "cash_dividend,forward_split,reverse_split", "start": "2016-01-01", "end": FINE, "limit": 1000}
    out = {}
    for j in pagine("https://data.alpaca.markets/v1/corporate-actions", par, "corporate_actions"):
        for k, v in j.items():
            out.setdefault(k, []).extend(v)
    f.write_text(json.dumps(out))


def minuti():
    """Prezzo delle 15:45 (12:45 a metà orario): chiusura dell'ultima barra da 15 minuti di Alpaca che comincia fra 45 e 15 minuti
    prima della chiusura. È lo stesso ultimo scambio della barra al minuto delle 15:44 (le due barre nascono dagli stessi scambi);
    con le barre da 15 minuti bastano poche richieste invece di 2.300 (limite di Alpaca)."""
    f = DATI / "alpaca_1545.csv"
    if f.exists():
        return
    cal = get("https://paper-api.alpaca.markets/v2/calendar", {"start": "2016-01-01", "end": FINE})
    chiude = {g["date"]: pd.Timestamp(f"{g['date']} {g['close']}", tz="America/New_York") for g in cal}
    righe = []
    for s in SEGNALE_1545:
        par = {"symbols": s, "timeframe": "15Min", "start": "2016-01-01", "end": "2024-12-31T23:00:00-05:00", "limit": 10000,
               "adjustment": "split", "feed": "sip"}
        ultime = {}
        for j in pagine("https://data.alpaca.markets/v2/stocks/bars", par, "bars"):
            for b in j.get(s, []):
                t = pd.Timestamp(b["t"]).tz_convert("America/New_York")
                g = t.strftime("%Y-%m-%d")
                c = chiude.get(g)
                if c is not None and c - pd.Timedelta(minutes=45) <= t <= c - pd.Timedelta(minutes=30):
                    ultime[g] = (g, c.strftime("%H:%M"), s, t.isoformat(), b["c"])
        righe += list(ultime.values())
    d = pd.DataFrame(righe, columns=["data", "chiusura", "simbolo", "ora_barra", "prezzo"]).sort_values(["data", "simbolo"])
    d.index = pd.to_datetime(d["data"])
    vault.controlla_serie(d)
    d.to_csv(f, index=False)


def yahoo(s, cartella=DATI, fine="2025-01-01"):
    f = cartella / f"yahoo_{s}.csv"
    if f.exists():
        return
    import yfinance as yf
    d = None
    for _ in range(5):
        d = yf.Ticker(s).history(start="2009-01-01", end=fine, auto_adjust=False, actions=True)
        if d is not None and len(d):
            break
        time.sleep(3)
    assert d is not None and len(d), s
    d.index = pd.DatetimeIndex(d.index).tz_localize(None).normalize()
    d = d.rename(columns={"Adj Close": "AdjClose"})
    if cartella == DATI:
        d = vault.taglia(d)
        vault.controlla_serie(d)
    else:
        d = d[d.index <= FINE_CHIUSO]
        vault.controlla_serie(d, prova=142)
    d.to_csv(f, index_label="data")


if __name__ == "__main__":
    if "--chiuso" in sys.argv:
        assert vault.aperta(142), "periodo chiuso non aperto per la prova 142"
        CHIUSO.mkdir(exist_ok=True)
        for s in FONDI:
            yahoo(s, CHIUSO, "2026-12-12")
        cartella = CHIUSO
    else:
        DATI.mkdir(exist_ok=True)
        for s in FONDI:
            yahoo(s)
            for agg in ("raw", "all"):
                alpaca(s, agg)
        operazioni()
        minuti()
        cartella = DATI
    for f in sorted(cartella.glob("yahoo_*.csv")):
        d = pd.read_csv(f, index_col=0, parse_dates=True)
        print(f.name, len(d), d.index.min().date(), d.index.max().date())
