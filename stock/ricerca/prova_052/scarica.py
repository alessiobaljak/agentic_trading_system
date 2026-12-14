"""Prova 52: scarico piano delle visite giornaliere di Wikipedia (API di Wikimedia, senza chiave, solo visite di persone).
Una richiesta ogni 15 secondi, un anno solare alla volta per pagina, fino a 6 tentativi con attese di 30, 60, 120, 240, 480 secondi sul 429.
Niente dopo il 31 dicembre 2024 (periodo chiuso). Salva in stock/ricerca/dati/p52_wikipedia/<pagina>_<anno>.json (un file per anno, riprende da dove era).

    python3 -m stock.ricerca.prova_052.scarica
"""
from __future__ import annotations

import json
import sys
import time

import pandas as pd
import requests

from stock.ricerca.dati_comuni import DATI
from stock.ricerca import vault

URL = "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/{t}/daily/{a}/{b}"
PAGINE = ["Recession", "Stock_market_crash", "Debt", "Inflation", "Unemployment", "Bankruptcy", "Federal_Reserve", "Financial_crisis",
          "Stock_market", "Interest_rate"]
ANNI = list(range(2015, 2025))
PAUSA = 15
ATTESE = [30, 60, 120, 240, 480]
CARTELLA = DATI / "p52_wikipedia"
INTESTAZIONE = {"User-Agent": "ricerca-azioni/1.0"}


def file_di(pagina: str, anno: int):
    return CARTELLA / f"{pagina}_{anno}.json"


def scarica_anno(pagina: str, anno: int) -> str:
    """Ritorna 'ok', '404' o 'errore'. Scrive il file solo se ok o 404."""
    f = file_di(pagina, anno)
    if f.exists():
        return "gia"
    a = f"{anno}0701" if anno == 2015 else f"{anno}0101"
    b = f"{anno}1231"
    ultimo = None
    for tentativo in range(6):
        time.sleep(PAUSA)
        try:
            r = requests.get(URL.format(t=pagina, a=a, b=b), headers=INTESTAZIONE, timeout=60)
        except requests.RequestException as e:
            ultimo = repr(e)
            r = None
        if r is not None and r.status_code == 200:
            righe = [(it["timestamp"][:8], it["views"]) for it in r.json()["items"]]
            f.write_text(json.dumps(righe), encoding="utf-8")
            return "ok"
        if r is not None and r.status_code == 404:
            f.write_text("[]", encoding="utf-8")
            return "404"
        ultimo = ultimo if r is None else f"HTTP {r.status_code}"
        if tentativo < len(ATTESE):
            print(f"  {pagina} {anno}: {ultimo}, attendo {ATTESE[tentativo]} s", flush=True)
            time.sleep(ATTESE[tentativo])
    print(f"  {pagina} {anno}: FALLITO ({ultimo})", flush=True)
    return "errore"


def carica(pagina: str) -> pd.Series:
    """Serie giornaliera delle visite (giorni mancanti non inclusi), fino al 31/12/2024."""
    righe = []
    for anno in ANNI:
        f = file_di(pagina, anno)
        if f.exists():
            righe += json.loads(f.read_text(encoding="utf-8"))
    s = pd.Series({pd.Timestamp(d): v for d, v in righe}, dtype=float).sort_index()
    s = vault.taglia(s)
    vault.controlla_serie(s, prova=52)
    return s


if __name__ == "__main__":
    CARTELLA.mkdir(parents=True, exist_ok=True)
    esiti = {}
    for p in PAGINE:
        for a in ANNI:
            esiti[(p, a)] = scarica_anno(p, a)
        print(p, {a: esiti[(p, a)] for a in ANNI}, flush=True)
    mancanti = [k for k, v in esiti.items() if v == "errore"]
    print("fine; anni falliti:", mancanti)
    sys.exit(1 if mancanti else 0)
