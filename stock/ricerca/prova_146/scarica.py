"""Prova 146: scarico da Alpaca (chiavi aggiunte dal proxy), niente dopo il 31/12/2024. SPY e IEF: barre da 15 minuti (prezzo delle
15:45), giornaliere grezze e rettificate e dividendi (solo controllo), calendario di borsa (giorni a metà orario).
Lancio dalla radice: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_146.scarica"""
import json
import time
from pathlib import Path

import pandas as pd
import requests

from stock.ricerca import vault

DATI = Path(__file__).resolve().parent / "dati"
FONDI = ["SPY", "IEF"]
FINE = "2024-12-31"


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


def giornaliere(s, agg):
    f = DATI / f"alpaca_{s}_{agg}.csv"
    if f.exists():
        return
    par = {"symbols": s, "timeframe": "1Day", "start": "2016-01-01", "end": FINE, "limit": 10000, "adjustment": agg, "feed": "sip"}
    righe = [(b["t"][:10], b["o"], b["c"]) for j in pagine("https://data.alpaca.markets/v2/stocks/bars", par, "bars") for b in j.get(s, [])]
    d = pd.DataFrame(righe, columns=["data", "Open", "Close"]).set_index("data")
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
    """Prezzo delle 15:45 (12:45 nei giorni a metà orario): chiusura della barra da 15 minuti che comincia 30 minuti prima della chiusura
    (o, se manca, quella che comincia 45 minuti prima). Come la prova 142."""
    f = DATI / "alpaca_1545.csv"
    if f.exists():
        return
    cal = get("https://paper-api.alpaca.markets/v2/calendar", {"start": "2016-01-01", "end": FINE})
    chiude = {g["date"]: pd.Timestamp(f"{g['date']} {g['close']}", tz="America/New_York") for g in cal}
    righe = []
    for s in FONDI:
        par = {"symbols": s, "timeframe": "15Min", "start": "2016-01-01", "end": "2024-12-31T23:00:00-05:00", "limit": 10000,
               "adjustment": "split", "feed": "sip"}
        ultime = {}
        for j in pagine("https://data.alpaca.markets/v2/stocks/bars", par, "bars"):
            for b in j.get(s, []):
                t = pd.Timestamp(b["t"]).tz_convert("America/New_York")
                g = t.strftime("%Y-%m-%d")
                c = chiude.get(g)
                if c is not None and c - pd.Timedelta(minutes=45) <= t <= c - pd.Timedelta(minutes=30):
                    ultime[g] = (g, c.strftime("%H:%M"), s, t.strftime("%H:%M"), b["c"])
        righe += list(ultime.values())
    d = pd.DataFrame(righe, columns=["data", "chiusura", "simbolo", "ora_barra", "prezzo"]).sort_values(["data", "simbolo"])
    d.index = pd.to_datetime(d["data"])
    vault.controlla_serie(d)
    d.to_csv(f, index=False)


if __name__ == "__main__":
    DATI.mkdir(exist_ok=True)
    for s in FONDI:
        for agg in ("raw", "all"):
            giornaliere(s, agg)
    operazioni()
    minuti()
    d = pd.read_csv(DATI / "alpaca_1545.csv")
    print(d.groupby("simbolo")["data"].agg(["count", "min", "max"]).to_string())
