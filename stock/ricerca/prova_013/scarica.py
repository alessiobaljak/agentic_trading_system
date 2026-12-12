"""Prova 13: scarico delle barre 'raw' (non aggiustate) di Alpaca per i giorni campionati (un giorno su 10 di SPY 2016-2024).
Per ogni giorno e per i titoli dell'universo del mese: barre al minuto 09:25-09:35 e 15:55-16:05 e la barra giornaliera.
Lanciare dalla radice:  python3 -m stock.ricerca.prova_013.scarica"""
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import requests

from stock.ricerca import dati_comuni as dc, vault

DATI = dc.DATI
URL = "https://data.alpaca.markets/v2/stocks/bars"
FINESTRE = {"ap": ("09:25", "09:36"), "ch": ("15:55", "16:06")}


def giorni_campionati() -> list[pd.Timestamp]:
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31")
    cal = vault.taglia(spy).index.tz_localize(None).normalize()
    return list(cal[::10])


def _chiedi(simboli, tf, inizio, fine):
    righe, pagina = [], None
    while True:
        par = {"symbols": ",".join(simboli), "timeframe": tf, "start": inizio, "end": fine, "limit": 10000,
               "adjustment": "raw", "feed": "sip"}
        if pagina:
            par["page_token"] = pagina
        for tentativo in range(8):
            try:
                r = requests.get(URL, params=par, timeout=90)
            except requests.RequestException:
                time.sleep(3 + tentativo * 2); continue
            if r.status_code == 429:
                time.sleep(4 + tentativo * 2); continue
            break
        else:
            raise RuntimeError("troppi tentativi")
        if r.status_code == 400 and not pagina:
            if len(simboli) == 1:
                return []
            m = len(simboli) // 2
            return _chiedi(simboli[:m], tf, inizio, fine) + _chiedi(simboli[m:], tf, inizio, fine)
        r.raise_for_status()
        j = r.json()
        for s, bb in (j.get("bars") or {}).items():
            for b in bb:
                righe.append({"simbolo": s, "ora": b["t"], "Open": b["o"], "High": b["h"], "Low": b["l"], "Close": b["c"],
                              "Volume": b["v"], "PrezzoMedio": b.get("vw")})
        pagina = j.get("next_page_token")
        if not pagina:
            return righe


def file_giorno(g: pd.Timestamp, tipo: str) -> Path:
    return DATI / f"p13_raw_{tipo}_{g.date()}.csv.gz"


def scarica_giorno(args):
    g, simboli = args
    esito = []
    for tipo in ("ap", "ch", "g"):
        f = file_giorno(g, tipo)
        if f.exists():
            continue
        righe = []
        for i in range(0, len(simboli), 100):
            blocco = simboli[i:i + 100]
            off = pd.Timestamp(f"{g.date()} 12:00", tz=dc.NEW_YORK).strftime("%z")
            off = off[:3] + ":" + off[3:]
            if tipo == "g":      # correzione: l'ora legale spostava il giorno (la barra del giorno d sta alle 00:00 di New York)
                righe += _chiedi(blocco, "1Day", f"{g.date()}T00:00:00{off}", f"{g.date()}T23:59:00{off}")
            else:
                a, b = FINESTRE[tipo]
                righe += _chiedi(blocco, "1Min", f"{g.date()}T{a}:00{off}", f"{g.date()}T{b}:00{off}")
        d = pd.DataFrame(righe, columns=["simbolo", "ora", "Open", "High", "Low", "Close", "Volume", "PrezzoMedio"])
        d.to_csv(f, index=False)
        esito.append((tipo, len(d)))
    return g, esito


def main():
    u = dc.universo_mensile(500)
    gm = {m: sorted(set(x["simbolo"])) for m, x in u.groupby("mese")}
    giorni = giorni_campionati()
    lavori = [(g, gm.get(g.to_period("M").to_timestamp(), [])) for g in giorni]
    lavori = [(g, s) for g, s in lavori if s]
    print("giorni campionati", len(giorni), "con universo", len(lavori), flush=True)
    fatti = 0
    with ThreadPoolExecutor(max_workers=4) as ex:
        for g, es in ex.map(scarica_giorno, lavori):
            fatti += 1
            if fatti % 20 == 0:
                print(fatti, g.date(), es, flush=True)
    print("finito", fatti)


if __name__ == "__main__":
    main()
