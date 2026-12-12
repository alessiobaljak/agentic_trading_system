"""Prova 19: scarico delle barre al minuto di Alpaca, seduta 09:30-15:59 (ora di New York), per giorno, compresso in stock/ricerca/dati/.
Per ogni giorno: SPY, QQQ, IWM + le 30 azioni piu' scambiate del mese del giorno e del mese dopo (per le medie a 20 giorni).
Un file per giorno: p19_min_AAAA-MM-GG.npz con 'simboli' (n,) e 'barre' (n, 390, 6) float32: Open, High, Low, Close, Volume, PrezzoMedio (NaN = barra mancante),
'quante' (n,) = barre vere. Lancio dalla radice:  python3 -m stock.ricerca.prova_019.scarica [AAAA-MM]   (senza argomento: tutto; con argomento: un mese di prova)"""
from __future__ import annotations

import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import requests

from stock.ricerca import dati_comuni as dc, vault

URL = "https://data.alpaca.markets/v2/stocks/bars"
FONDI3 = ["SPY", "QQQ", "IWM"]
N_AZIONI = 30
INIZIO, FINE = "2016-01-01", "2024-12-31"
STATISTICHE = {"richieste": 0, "righe": 0, "429": 0}


def file_giorno(g):
    return dc.DATI / f"p19_min_{pd.Timestamp(g).date()}.npz"


def _chiedi(simboli, a, b):
    righe, pagina = [], None
    while True:
        par = {"symbols": ",".join(simboli), "timeframe": "1Min", "start": a, "end": b, "limit": 10000, "adjustment": "all", "feed": "sip"}
        if pagina:
            par["page_token"] = pagina
        for tent in range(12):
            try:
                r = requests.get(URL, params=par, timeout=90)
            except requests.RequestException:
                time.sleep(3 + tent * 2); continue
            STATISTICHE["richieste"] += 1
            if r.status_code == 429:
                STATISTICHE["429"] += 1
                time.sleep(4 + tent * 2); continue
            if r.status_code >= 500:
                time.sleep(3 + tent * 2); continue
            break
        else:
            raise RuntimeError("troppi tentativi")
        if r.status_code == 400 and not pagina:
            if len(simboli) == 1:
                return []
            m = len(simboli) // 2
            return _chiedi(simboli[:m], a, b) + _chiedi(simboli[m:], a, b)
        r.raise_for_status()
        j = r.json()
        for s, bb in (j.get("bars") or {}).items():
            for x in bb:
                righe.append((s, x["t"], x["o"], x["h"], x["l"], x["c"], x["v"], x.get("vw")))
        pagina = j.get("next_page_token")
        if not pagina:
            return righe


def scarica_giorno(args):
    g, simboli = args
    f = file_giorno(g)
    if f.exists():
        return g, 0
    base = pd.Timestamp(f"{g.date()} 09:30", tz=dc.NEW_YORK)
    off = base.strftime("%z"); off = off[:3] + ":" + off[3:]
    righe = _chiedi(simboli, f"{g.date()}T09:30:00{off}", f"{g.date()}T15:59:59{off}")
    ind = {s: i for i, s in enumerate(simboli)}
    barre = np.full((len(simboli), 390, 6), np.nan, np.float32)
    if righe:
        d = pd.DataFrame(righe, columns=["s", "t", "o", "h", "l", "c", "v", "vw"])
        k = ((pd.to_datetime(d["t"], utc=True) - base.tz_convert("UTC")).dt.total_seconds() / 60).round().astype(int).to_numpy()
        ok = (k >= 0) & (k < 390)
        d, k = d[ok], k[ok]
        i = d["s"].map(ind).to_numpy()
        for c, nome in enumerate(["o", "h", "l", "c", "v", "vw"]):
            barre[i, k, c] = d[nome].astype(float).to_numpy()
    quante = np.isfinite(barre[:, :, 3]).sum(axis=1)
    np.savez_compressed(f, simboli=np.array(simboli), barre=barre, quante=quante)
    return g, int(quante.sum())


def lavori(mese=None):
    u = dc.universo_mensile(500)
    top = {m: list(x["simbolo"].iloc[:N_AZIONI]) for m, x in u.groupby("mese")}
    spy = dc.barre_alpaca("SPY", "1Day", INIZIO, FINE)
    cal = vault.taglia(spy).index.tz_localize(None).normalize()
    out = []
    for g in cal:
        if mese and g.strftime("%Y-%m") != mese:
            continue
        m = g.to_period("M").to_timestamp()
        m1 = (g.to_period("M") + 1).to_timestamp()
        az = sorted(set(top.get(m, [])) | set(top.get(m1, [])))
        az = [s for s in az if s not in FONDI3]
        if not top.get(m) and not top.get(m1):
            continue
        out.append((g, FONDI3 + az))
    return out


def main():
    mese = sys.argv[1] if len(sys.argv) > 1 else None
    lv = lavori(mese)
    print("giorni", len(lv), "simboli per giorno (media)", np.mean([len(s) for _, s in lv]), flush=True)
    t0, fatti, righe = time.time(), 0, 0
    with ThreadPoolExecutor(max_workers=4) as ex:
        for g, n in ex.map(scarica_giorno, lv):
            fatti += 1; righe += n
            if fatti % 25 == 0 or fatti == len(lv):
                print(f"{fatti}/{len(lv)} {g.date()} righe {righe} richieste {STATISTICHE['richieste']} (429: {STATISTICHE['429']}) {time.time()-t0:.0f}s", flush=True)
    print("finito", fatti, f"{time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
