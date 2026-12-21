"""Prova 124: scarico (solo letture su data.alpaca.markets, solo fino al 31/12/2024). Dalla radice:  python3 -m stock.ricerca.prova_124.scarica [costi|barre|grezzi]
  costi : barre al minuto 9:35, 9:36, 15:55, 15:56 dei titoli dell'universo del mese (PRIMA misura, nessun rendimento)  -> dati/c_AAAA-MM-GG.csv.gz
  barre : barre da 5 minuti 9:30-15:55: giornata intera per i titoli dell'universo del mese, 9:30-9:44 per i giorni di sola storia -> dati/b_AAAA-MM-GG.csv.gz
  grezzi: barre giornaliere NON aggiustate dei titoli dell'universo (per prezzo, volume, ATR in dollari veri) -> dati/giornalieri_grezzi.csv.gz
Riprende da dove si ferma. Il codice di richiesta è quello della 97/122 (dc._barre_molti), qui con aggiustamento a scelta."""
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

from stock.ricerca import dati_comuni as dc
from stock.ricerca.vault import FINE_SVILUPPO, taglia

QUI = Path(__file__).parent
DATI = QUI / "dati"; DATI.mkdir(exist_ok=True)
NY = dc.NEW_YORK
GRUPPO = 500


def calendario():
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31")
    spy.index = spy.index.tz_localize(None).normalize()
    return taglia(spy).index


def universo():
    u = dc.universo_mensile(500)
    u["mese"] = pd.to_datetime(u["mese"])
    return u


def finestre(u):
    g = u.groupby("simbolo")["mese"].agg(["min", "max"])
    g["ini"] = g["min"] - pd.Timedelta(days=45)
    g["fine"] = g["max"] + pd.offsets.MonthEnd(0)
    return g


import threading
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
        if r.status_code == 400 and not pagina:
            if len(simboli) == 1:
                return []
            m = len(simboli) // 2
            return richiedi(simboli[:m], tf, a, b, agg) + richiedi(simboli[m:], tf, a, b, agg)
        r.raise_for_status()
        j = r.json()
        for s, bb in (j.get("bars") or {}).items():
            for x in bb:
                righe.append((s, x["t"], x["o"], x["h"], x["l"], x["c"], x["v"]))
        pagina = j.get("next_page_token")
        if not pagina:
            return righe


COL = ["simbolo", "ora", "Open", "High", "Low", "Close", "Volume"]


def _ts(g, h, m, s=0):
    return pd.Timestamp(g.year, g.month, g.day, h, m, s, tz=NY).isoformat()


def _scrivi(f, righe):
    tmp = f.with_name(f.name + ".tmp")
    pd.DataFrame(righe, columns=COL).to_csv(tmp, index=False, compression="gzip")
    tmp.rename(f)


def lavoro_costi(args):
    g, simboli = args
    f = DATI / f"c_{g.date()}.csv.gz"
    if f.exists():
        return 0
    righe = []
    for h, m in ((9, 35), (15, 55)):
        for i in range(0, len(simboli), 900):
            righe += richiedi(simboli[i:i + 900], "1Min", _ts(g, h, m), _ts(g, h, m + 1, 59))
    _scrivi(f, righe)
    return len(righe)


def lavoro_barre(args):
    g, pieni, storia = args
    f = DATI / f"b_{g.date()}.csv.gz"
    if f.exists():
        return 0
    righe = []
    for i in range(0, len(pieni), GRUPPO):
        righe += richiedi(pieni[i:i + GRUPPO], "5Min", _ts(g, 9, 30), _ts(g, 15, 59, 59))
    for i in range(0, len(storia), 900):
        righe += richiedi(storia[i:i + 900], "5Min", _ts(g, 9, 30), _ts(g, 9, 44, 59))
    _scrivi(f, righe)
    return len(righe)


def piani():
    cal = calendario(); u = universo(); w = finestre(u)
    per_mese = {m: set(x["simbolo"]) for m, x in u.groupby("mese")}
    out = []
    for g in cal:
        m = pd.Timestamp(g.year, g.month, 1)
        pieni = sorted(per_mese.get(m, set()))
        storia = sorted(set(w.index[(w["ini"] <= g) & (w["fine"] >= g)]) - set(pieni))
        out.append((g, pieni, storia))
    return out


def esegui(fn, lavori, nome):
    n = 0; t0 = time.time()
    with ThreadPoolExecutor(20) as ex:
        for k in ex.map(fn, lavori):
            n += 1
            if n % 100 == 0:
                print(nome, n, "di", len(lavori), f"{time.time() - t0:.0f}s", flush=True)
    print(nome, "finito", n)


def grezzi():
    f = DATI / "giornalieri_grezzi.csv.gz"
    if f.exists():
        return
    simboli = sorted(universo()["simbolo"].unique()); righe = []
    for i in range(0, len(simboli), 50):
        righe += richiedi(simboli[i:i + 50], "1Day", "2015-12-01T00:00:00-05:00", "2024-12-31T23:59:00-05:00", agg="raw")
    d = pd.DataFrame(righe, columns=COL)
    d["ora"] = pd.to_datetime(d["ora"], utc=True).dt.tz_convert(NY).dt.tz_localize(None).dt.normalize()
    d = d[d["ora"] <= FINE_SVILUPPO]
    d.to_csv(f, index=False, compression="gzip")
    print("grezzi", len(d))


if __name__ == "__main__":
    cosa = sys.argv[1] if len(sys.argv) > 1 else "tutto"
    P = piani()
    if cosa in ("costi", "tutto"):
        esegui(lavoro_costi, [(g, sorted(set(p) )) for g, p, s in P], "costi")
    if cosa in ("grezzi", "tutto"):
        grezzi()
    if cosa in ("barre", "tutto"):
        esegui(lavoro_barre, P, "barre")
