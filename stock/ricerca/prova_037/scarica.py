"""Prova 37: scarico dei minuti (e delle barre da 5 minuti per la storia) di Alpaca, seduta 09:30-15:59 di New York.
Per ogni giorno di borsa del 2016-2024 (vault: niente dopo il 31/12/2024):
  * T(giorno) = i 100 titoli piu' scambiati in dollari del mese prima (universo_mensile(500)); i loro minuti stanno in
    p19_min_<giorno>.npz (se la prova 19 li aveva gia') oppure in p37_min_<giorno>.npz (i mancanti): 'simboli', 'barre' (n, 390, 6) float32
    Open, High, Low, Close, Volume, PrezzoMedio (NaN = minuto senza scambi);
  * H(giorno) = i titoli che servono solo per la storia della macchina del tempo (sono fra i 100 di un mese dopo e il giorno cade nei 60 giorni di
    calendario prima di quel mese) e non sono in T: barre da 5 minuti in p37_h5_<giorno>.npz: 'simboli', 'barre' (n, 78, 5) Open, High, Low, Close, Volume.
Lancio dalla radice:  python3 -m stock.ricerca.prova_037.scarica [--misura AAAA-MM-GG] [AAAA-MM]"""
from __future__ import annotations

import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import requests

from stock.ricerca import dati_comuni as dc, vault

URL = "https://data.alpaca.markets/v2/stocks/bars"
N_TOP = 100
GIORNI_STORIA = 60          # giorni di calendario (range=60d di Yahoo nella skill)
STAT = {"richieste": 0, "429": 0}


def f_min(g):
    return dc.DATI / f"p37_min_{pd.Timestamp(g).date()}.npz"


def f_h5(g):
    return dc.DATI / f"p37_h5_{pd.Timestamp(g).date()}.npz"


def f_p19(g):
    return dc.DATI / f"p19_min_{pd.Timestamp(g).date()}.npz"


def _chiedi(simboli, intervallo, a, b):
    righe, pagina = [], None
    while True:
        par = {"symbols": ",".join(simboli), "timeframe": intervallo, "start": a, "end": b, "limit": 10000, "adjustment": "all", "feed": "sip"}
        if pagina:
            par["page_token"] = pagina
        for tent in range(12):
            try:
                r = requests.get(URL, params=par, timeout=90)
            except requests.RequestException:
                time.sleep(3 + tent * 2)
                continue
            STAT["richieste"] += 1
            if r.status_code == 429:
                STAT["429"] += 1
                time.sleep(4 + tent * 2)
                continue
            if r.status_code >= 500:
                time.sleep(3 + tent * 2)
                continue
            break
        else:
            raise RuntimeError("troppi tentativi")
        if r.status_code == 400 and not pagina:
            if len(simboli) == 1:
                return []
            m = len(simboli) // 2
            return _chiedi(simboli[:m], intervallo, a, b) + _chiedi(simboli[m:], intervallo, a, b)
        r.raise_for_status()
        j = r.json()
        for s, bb in (j.get("bars") or {}).items():
            for x in bb:
                righe.append((s, x["t"], x["o"], x["h"], x["l"], x["c"], x["v"], x.get("vw")))
        pagina = j.get("next_page_token")
        if not pagina:
            return righe


def insiemi():
    """Per ogni giorno di borsa: (T ordinata per scambi, H da barre a 5 minuti). Calendario = giorni dello SPY."""
    u = dc.universo_mensile(500)
    top = {m: list(x["simbolo"].iloc[:N_TOP]) for m, x in u.groupby("mese")}
    mesi = sorted(top)
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31")
    cal = vault.taglia(spy).index.tz_localize(None).normalize()
    out = []
    for g in cal:
        m = g.to_period("M").to_timestamp()
        T = top.get(m, [])          # gennaio 2016: nessun universo (serve il mese prima), ma servono le barre da 5 minuti per la storia di febbraio
        H = set()
        for mm in mesi:
            if mm > m and mm - pd.Timedelta(days=GIORNI_STORIA) <= g:
                H |= set(top[mm])
        H -= set(T)
        if T or H:
            out.append((g, T, sorted(H)))
    return out


def _offset(g):
    base = pd.Timestamp(f"{g.date()} 09:30", tz=dc.NEW_YORK)
    off = base.strftime("%z")
    return base, off[:3] + ":" + off[3:]


def scarica_giorno(args):
    g, T, H = args
    fatte = 0
    base, off = _offset(g)
    a, b = f"{g.date()}T09:30:00{off}", f"{g.date()}T15:59:59{off}"
    if not f_min(g).exists():
        gia = set()
        if f_p19(g).exists():
            gia = set(np.load(f_p19(g))["simboli"].tolist())
        mancano = [s for s in T if s not in gia]
        barre = np.full((len(mancano), 390, 6), np.nan, np.float32)
        if mancano:
            righe = _chiedi(mancano, "1Min", a, b)
            if righe:
                ind = {s: i for i, s in enumerate(mancano)}
                d = pd.DataFrame(righe, columns=["s", "t", "o", "h", "l", "c", "v", "vw"])
                k = ((pd.to_datetime(d["t"], utc=True) - base.tz_convert("UTC")).dt.total_seconds() / 60).round().astype(int).to_numpy()
                ok = (k >= 0) & (k < 390)
                d, k = d[ok], k[ok]
                i = d["s"].map(ind).to_numpy()
                for c, nome in enumerate(["o", "h", "l", "c", "v", "vw"]):
                    barre[i, k, c] = d[nome].astype(float).to_numpy()
        np.savez_compressed(f_min(g), simboli=np.array(mancano), barre=barre)
        fatte += len(mancano)
    if not f_h5(g).exists():
        barre = np.full((len(H), 78, 5), np.nan, np.float32)
        if H:
            righe = _chiedi(H, "5Min", a, b)
            if righe:
                ind = {s: i for i, s in enumerate(H)}
                d = pd.DataFrame(righe, columns=["s", "t", "o", "h", "l", "c", "v", "vw"])
                k = ((pd.to_datetime(d["t"], utc=True) - base.tz_convert("UTC")).dt.total_seconds() / 300).round().astype(int).to_numpy()
                ok = (k >= 0) & (k < 78)
                d, k = d[ok], k[ok]
                i = d["s"].map(ind).to_numpy()
                for c, nome in enumerate(["o", "h", "l", "c", "v"]):
                    barre[i, k, c] = d[nome].astype(float).to_numpy()
        np.savez_compressed(f_h5(g), simboli=np.array(H), barre=barre)
        fatte += len(H)
    return g, fatte


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    lv = insiemi()
    if "--misura" in sys.argv:
        g0 = pd.Timestamp(sys.argv[sys.argv.index("--misura") + 1])
        lv = [x for x in lv if x[0] == g0]
    elif args:
        lv = [x for x in lv if x[0].strftime("%Y-%m") == args[0]]
    print("giorni", len(lv), "T medio", np.mean([len(x[1]) for x in lv]), "H medio", np.mean([len(x[2]) for x in lv]), flush=True)
    t0, fatti, righe = time.time(), 0, 0
    with ThreadPoolExecutor(max_workers=4) as ex:
        for g, n in ex.map(scarica_giorno, lv):
            fatti += 1
            righe += n
            if fatti % 50 == 0 or fatti == len(lv):
                print(f"{fatti}/{len(lv)} {g.date()} simboli-giorno {righe} richieste {STAT['richieste']} (429: {STAT['429']}) {time.time()-t0:.0f}s", flush=True)
    print("finito", fatti, f"{time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
