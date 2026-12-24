"""Prova 167: scarico dei dati (solo lettura da data.alpaca.markets, niente dopo il 2024). Riprende da dove era.
    python3 -m stock.ricerca.prova_167.scarica giornalieri | minuti | quote"""
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import requests

from stock.ricerca import dati_comuni as dc
from stock.ricerca.prova_013 import scarica as s13

D = dc.DATI / "p167"
D.mkdir(parents=True, exist_ok=True)
COL = ["simbolo", "ora", "Open", "High", "Low", "Close", "Volume", "PrezzoMedio"]


def salva(d, f):
    t = f.with_name("tmp_" + f.name)
    d.to_csv(t, index=False)
    t.replace(f)


def _riprova(fun, *a):
    for t in range(6):
        try:
            return fun(*a)
        except requests.RequestException:
            if t == 5:
                raise
            time.sleep(5 + 5 * t)


def _barre(simboli, adj):
    """Come dati_comuni._barre_molti, con l'aggiustamento scelto."""
    if adj == "all":
        return _riprova(dc._barre_molti, simboli, "1Day", "2016-01-01", "2024-12-31")
    return _riprova(s13._chiedi, simboli, "1Day", "2016-01-01", "2024-12-31")   # raw


def pezzo(args):
    i, simboli, adj = args
    f = D / f"{adj}_{i:03d}.csv.gz"
    if f.exists():
        return
    d = pd.DataFrame(_barre(simboli, adj), columns=COL)[["simbolo", "ora", "Open", "Close", "Volume"]]
    d["ora"] = pd.to_datetime(d["ora"], utc=True).dt.tz_convert(dc.NEW_YORK).dt.strftime("%Y-%m-%d")
    salva(d[d["ora"] <= "2024-12-31"], f)


def giornalieri():
    simboli = sorted(dc.universo_mensile(1500)["simbolo"].unique())
    print("simboli nei 1500:", len(simboli), flush=True)
    lavori = [(i // 50, simboli[i:i + 50], adj) for adj in ("all", "raw") for i in range(0, len(simboli), 50)]
    with ThreadPoolExecutor(max_workers=3) as ex:
        for k, _ in enumerate(ex.map(pezzo, lavori)):
            if k % 25 == 0:
                print(k, "/", len(lavori), flush=True)
    print("finito giornalieri")


def nuovi_per_mese():
    u15, u5 = dc.universo_mensile(1500), dc.universo_mensile(500)
    a = {m: set(x["simbolo"]) for m, x in u15.groupby("mese")}
    b = {m: set(x["simbolo"]) for m, x in u5.groupby("mese")}
    return {m: sorted(a[m] - b.get(m, set())) for m in a}


def giorno_minuti(args):
    g, simboli = args
    for tipo in ("ap", "ch", "g"):
        f = D / f"min_{tipo}_{g.date()}.csv.gz"
        if f.exists():
            continue
        off = pd.Timestamp(f"{g.date()} 12:00", tz=dc.NEW_YORK).strftime("%z")
        off = off[:3] + ":" + off[3:]
        righe = []
        for i in range(0, len(simboli), 100):
            blocco = simboli[i:i + 100]
            if tipo == "g":
                righe += _riprova(s13._chiedi, blocco, "1Day", f"{g.date()}T00:00:00{off}", f"{g.date()}T23:59:00{off}")
            else:
                a, b = s13.FINESTRE[tipo]
                righe += _riprova(s13._chiedi, blocco, "1Min", f"{g.date()}T{a}:00{off}", f"{g.date()}T{b}:00{off}")
        salva(pd.DataFrame(righe, columns=COL), f)


def minuti():
    gm = nuovi_per_mese()
    lavori = [(g, gm.get(g.to_period("M").to_timestamp(), [])) for g in s13.giorni_campionati()]
    lavori = [(g, s) for g, s in lavori if s]
    print("giorni con universo", len(lavori), flush=True)
    with ThreadPoolExecutor(max_workers=2) as ex:
        for k, _ in enumerate(ex.map(giorno_minuti, lavori)):
            if k % 20 == 0:
                print(k, "/", len(lavori), flush=True)
    print("finito minuti")


def quote_di(args):
    g, s, nome, inizio, fine, ordine = args
    par = {"symbols": s, "start": inizio, "end": fine, "limit": 100, "feed": "sip", "sort": ordine}
    for t in range(8):
        try:
            r = requests.get("https://data.alpaca.markets/v2/stocks/quotes", params=par, timeout=60)
        except requests.RequestException:
            time.sleep(3 + 2 * t)
            continue
        if r.status_code == 429:
            time.sleep(4 + 2 * t)
            continue
        break
    else:
        return None
    if r.status_code != 200:
        return (g, s, nome, np.nan, 0, r.status_code)
    q = (r.json().get("quotes") or {}).get(s, [])
    v = [(x["ap"] - x["bp"]) / (x["ap"] + x["bp"]) for x in q if x.get("ap", 0) > 0 and x.get("bp", 0) > 0 and x["ap"] >= x["bp"]]
    return (g, s, nome, float(np.median(v)) if v else np.nan, len(v), 200)


def quote():
    """Campione scritto da prova.py (parte A) in risultati/campione_quote.csv."""
    from pathlib import Path
    q = Path(__file__).parent / "risultati"
    c = pd.read_csv(q / "campione_quote.csv", dtype={"simbolo": str}, keep_default_na=False)
    lavori = []
    for r in c.itertuples():
        off = pd.Timestamp(f"{r.giorno} 12:00", tz=dc.NEW_YORK).strftime("%z")
        off = off[:3] + ":" + off[3:]
        lavori.append((r.giorno, r.simbolo, "ch", f"{r.giorno}T15:59:00{off}", f"{r.giorno}T16:00:00{off}", "desc"))
        lavori.append((r.giorno, r.simbolo, "ap", f"{r.giorno}T09:31:00{off}", f"{r.giorno}T09:36:00{off}", "asc"))
    with ThreadPoolExecutor(max_workers=3) as ex:
        out = [x for x in ex.map(quote_di, lavori) if x]
    pd.DataFrame(out, columns=["giorno", "simbolo", "asta", "mezzo_scarto", "n", "stato"]).to_csv(q / "quote.csv", index=False)
    print("finito quote", len(out), "di", len(lavori))


if __name__ == "__main__":
    {"giornalieri": giornalieri, "minuti": minuti, "quote": quote}[sys.argv[1]]()
