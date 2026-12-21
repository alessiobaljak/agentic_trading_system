"""Prova 126: scarico (solo letture su data.alpaca.markets, solo fino al 31/12/2024). Dalla radice:  python3 -m stock.ricerca.prova_126.scarica [giornalieri|minuti]
  giornalieri: barre giornaliere aggiustate di QQQ, SPY, TQQQ dal 2015-11-01 (ATR e calendario) -> dati/giornalieri.csv.gz
  minuti: barre al minuto 9:30-15:59 dei tre fondi, un file per giorno -> dati/m_AAAA-MM-GG.csv.gz (riprende da dove si ferma)"""
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

from stock.ricerca.vault import FINE_SVILUPPO

QUI = Path(__file__).parent
DATI = QUI / "dati"; DATI.mkdir(exist_ok=True)
NY = "America/New_York"
FONDI = ["QQQ", "SPY", "TQQQ"]
COL = ["simbolo", "ora", "Open", "High", "Low", "Close", "Volume"]
_L = threading.Lock(); _ULT = [0.0]


def _passo():
    with _L:
        a = max(0.0, _ULT[0] + 0.34 - time.time()); _ULT[0] = time.time() + a
    time.sleep(a)


def richiedi(simboli, tf, a, b, agg="all"):
    import requests
    righe, pagina = [], None
    while True:
        par = {"symbols": ",".join(simboli), "timeframe": tf, "start": a, "end": b, "limit": 10000, "adjustment": agg, "feed": "sip"}
        if pagina:
            par["page_token"] = pagina
        _passo()
        try:
            r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=90)
        except requests.RequestException:
            time.sleep(5); continue
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(5); continue
        r.raise_for_status()
        j = r.json()
        for s, bb in (j.get("bars") or {}).items():
            for x in bb:
                righe.append((s, x["t"], x["o"], x["h"], x["l"], x["c"], x["v"]))
        pagina = j.get("next_page_token")
        if not pagina:
            return righe


def _ts(g, h, m, s=0):
    return pd.Timestamp(g.year, g.month, g.day, h, m, s, tz=NY).isoformat()


def giornalieri():
    f = DATI / "giornalieri.csv.gz"
    if f.exists():
        return
    righe = richiedi(FONDI, "1Day", "2015-11-01T00:00:00-05:00", "2024-12-31T23:59:00-05:00")
    d = pd.DataFrame(righe, columns=COL)
    d["ora"] = pd.to_datetime(d["ora"], utc=True).dt.tz_convert(NY).dt.tz_localize(None).dt.normalize()
    d = d[d["ora"] <= FINE_SVILUPPO]
    d.to_csv(f, index=False, compression="gzip")
    print("giornalieri", len(d))


def calendario():
    d = pd.read_csv(DATI / "giornalieri.csv.gz", parse_dates=["ora"])
    s = d[(d["simbolo"] == "SPY") & (d["ora"] >= "2016-01-01") & (d["ora"] <= FINE_SVILUPPO)]
    return pd.DatetimeIndex(sorted(s["ora"]))


def lavoro(g):
    f = DATI / f"m_{g.date()}.csv.gz"
    if f.exists():
        return 0
    righe = richiedi(FONDI, "1Min", _ts(g, 9, 30), _ts(g, 15, 59, 59))
    tmp = f.with_name(f.name + ".tmp")
    pd.DataFrame(righe, columns=COL).to_csv(tmp, index=False, compression="gzip")
    tmp.rename(f)
    return len(righe)


def minuti():
    cal = list(calendario()); n = 0; t0 = time.time()
    with ThreadPoolExecutor(20) as ex:
        for _ in ex.map(lavoro, cal):
            n += 1
            if n % 200 == 0:
                print("minuti", n, "di", len(cal), f"{time.time() - t0:.0f}s", flush=True)
    print("minuti finito", n)


if __name__ == "__main__":
    cosa = sys.argv[1] if len(sys.argv) > 1 else "tutto"
    if cosa in ("giornalieri", "tutto"):
        giornalieri()
    if cosa in ("minuti", "tutto"):
        minuti()
