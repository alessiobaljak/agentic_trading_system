"""Prova 337: scarico dei dati (solo lettura). Al massimo 40 richieste al minuto ad Alpaca. Uso: python3 -m stock.ricerca.prova_337.scarica
In dati/p337/: aste.parquet, minuti.parquet (solo i minuti 15:44 e 12:44), giorni.parquet (barre giornaliere grezze), yahoo.json, calendario.json, titoli.json."""
import datetime as dt
import json
import time
from pathlib import Path

import pandas as pd
import requests

from stock.ricerca.scarica_aste import scegli

ETF = ["SOXX", "XBI", "XLF", "XLE", "XLK", "XOP", "GDX", "GDXJ", "IYR"]
TUTTI = ETF + ["SPY"]
D = Path(__file__).parents[1] / "dati" / "p337"
BASE = "https://data.alpaca.markets/"
ultimo = [0.0]


def chiedi(url, par, pausa=1.55):
    for k in range(60):
        time.sleep(max(0.0, ultimo[0] + pausa - time.time()))
        ultimo[0] = time.time()
        try:
            r = requests.get(url, params=par, timeout=90)
        except requests.RequestException:
            time.sleep(min(5 + 5 * k, 30)); continue
        if r.status_code == 200:
            return r.json()
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(5); continue
        raise RuntimeError(f"{r.status_code} {r.text[:200]}")
    raise RuntimeError("troppi tentativi")


def pagine(percorso, par):
    tok = None
    while True:
        p = dict(par, limit=10000, feed="sip")
        if tok:
            p["page_token"] = tok
        j = chiedi(BASE + percorso, p)
        yield j
        tok = j.get("next_page_token")
        if not tok:
            return


def aste():
    f = D / "aste.parquet"
    if f.exists():
        return
    R = []
    for j in pagine("v2/stocks/auctions", dict(symbols=",".join(TUTTI), start="2015-12-28", end="2024-12-31T23:59:00Z")):
        for s, L in (j.get("auctions") or {}).items():
            for r in L:
                R.append((s, r["d"], *scegli(r.get("o")), *scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])))
    d = pd.DataFrame(R, columns=["sim", "g", "ap", "ap_n", "ap_x", "ch", "ch_n", "ch_x"])
    d["g"] = pd.to_datetime(d["g"]); d.to_parquet(f)
    print("aste", len(d), flush=True)


def giorni():
    f = D / "giorni.parquet"
    if f.exists():
        return
    R = []
    for j in pagine("v2/stocks/bars", dict(symbols=",".join(TUTTI), timeframe="1Day", start="2015-12-28", end="2024-12-31T23:59:00Z", adjustment="raw")):
        for s, L in (j.get("bars") or {}).items():
            R += [(s, b["t"][:10], b["o"], b["h"], b["l"], b["c"], b["v"]) for b in L]
    d = pd.DataFrame(R, columns=["sim", "g", "o", "h", "l", "c", "v"])
    d["g"] = pd.to_datetime(d["g"]); d[d.v > 0].to_parquet(f)
    print("giorni", len(d), flush=True)


def minuti():
    f = D / "minuti.parquet"
    if f.exists():
        return
    parti = D / "tmp" / "minuti"; parti.mkdir(parents=True, exist_ok=True)
    for anno in range(2016, 2025):
        dest = parti / f"{anno}.parquet"
        if dest.exists():
            continue
        R, n = [], 0
        for j in pagine("v2/stocks/bars", dict(symbols=",".join(TUTTI), timeframe="1Min", start=f"{anno}-01-01",
                                              end=f"{anno}-12-31T23:59:00Z", adjustment="raw")):
            n += 1
            righe = [(s, b["t"], b["c"]) for s, L in (j.get("bars") or {}).items() for b in L if b["t"][14:16] == "44"]
            if righe:
                d = pd.DataFrame(righe, columns=["sim", "t", "p"])
                d["t"] = pd.to_datetime(d["t"], utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
                R.append(d[d.t.dt.hour.isin([12, 15])])
        pd.concat(R).to_parquet(dest)
        print("minuti", anno, "pagine", n, flush=True)
    pd.concat([pd.read_parquet(p) for p in sorted(parti.glob("*.parquet"))]).to_parquet(f)


def yahoo():
    f = D / "yahoo.json"
    if f.exists():
        return
    out = {}
    a = int(dt.datetime(2015, 12, 1, tzinfo=dt.timezone.utc).timestamp())
    b = int(dt.datetime(2024, 12, 31, 23, tzinfo=dt.timezone.utc).timestamp())
    for s in TUTTI:
        u = f"https://query1.finance.yahoo.com/v8/finance/chart/{s}"
        r = requests.get(u, params=dict(period1=a, period2=b, interval="1d", events="div,split"), headers={"User-Agent": "Mozilla/5.0"}, timeout=60)
        r.raise_for_status()
        x = r.json()["chart"]["result"][0]
        giorno = lambda t: str(dt.datetime.fromtimestamp(t, dt.timezone.utc).date())
        ev = x.get("events", {})
        out[s] = {"close": {giorno(t): c for t, c in zip(x["timestamp"], x["indicators"]["quote"][0]["close"]) if c},
                  "div": {giorno(v["date"]): v["amount"] for v in ev.get("dividends", {}).values()},
                  "split": {giorno(v["date"]): v["numerator"] / v["denominator"] for v in ev.get("splits", {}).values()}}
        time.sleep(2)
    f.write_text(json.dumps(out))
    print("yahoo", len(out), flush=True)


def altro():
    P = "https://paper-api.alpaca.markets/v2/"
    if not (D / "calendario.json").exists():
        (D / "calendario.json").write_text(json.dumps(chiedi(P + "calendar", dict(start="2016-01-01", end="2024-12-31"))))
    if not (D / "titoli.json").exists():
        out = {}
        for s in TUTTI:
            j = chiedi(P + "assets/" + s, {})
            out[s] = {k: j.get(k) for k in ("shortable", "easy_to_borrow", "exchange")}
        (D / "titoli.json").write_text(json.dumps(out))
    print("calendario e titoli", flush=True)


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True)
    yahoo(); altro(); aste(); giorni(); minuti()
    print("fatto", flush=True)
