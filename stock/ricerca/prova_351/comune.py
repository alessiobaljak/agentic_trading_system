"""Prova 351: percorsi e richieste (Alpaca al massimo 30 al minuto, SEC una ogni 2 secondi). Solo dati fino al 31/12/2024. Nessuna chiave letta."""
import time
from pathlib import Path
import pandas as pd
import requests

RIC = Path("/home/user/agentic_trading_system/stock/ricerca")
DATI = RIC / "dati"
D = DATI / "p351"
T = D / "tmp" / "r"
PROVA = RIC / "prova_351"
FINE = pd.Timestamp("2024-12-31")
NY = "America/New_York"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
_ultimo = {"alpaca": 0.0, "sec": 0.0}


def _aspetta(chi, passo):
    d = passo - (time.time() - _ultimo[chi])
    if d > 0:
        time.sleep(d)
    _ultimo[chi] = time.time()


def alpaca(percorso, par):
    """Una richiesta GET ai dati storici, con ripetizione."""
    for k in range(8):
        _aspetta("alpaca", 2.1)
        try:
            r = requests.get("https://data.alpaca.markets" + percorso, params=par, timeout=90)
        except requests.RequestException:
            time.sleep(5 * (k + 1))
            continue
        if r.status_code == 200:
            return r.json()
        if r.status_code in (429, 500, 502, 503, 504):
            time.sleep(15 * (k + 1))
            continue
        raise RuntimeError(f"alpaca {r.status_code} {r.text[:200]}")
    raise RuntimeError("alpaca: troppi tentativi")


def pagine(percorso, par, chiave):
    """Tutte le pagine: rende {simbolo: [righe]}."""
    tot, pag = {}, None
    while True:
        j = alpaca(percorso, dict(par, page_token=pag) if pag else par)
        for s, v in (j.get(chiave) or {}).items():
            tot.setdefault(s, []).extend(v)
        pag = j.get("next_page_token")
        if not pag:
            return tot


def sec(url):
    for k in range(6):
        _aspetta("sec", 2.05)
        try:
            r = requests.get(url, headers=UA, timeout=120)
        except requests.RequestException:
            time.sleep(10 * (k + 1))
            continue
        if r.status_code in (200, 404):
            return r
        time.sleep(30 * (k + 1))
    raise RuntimeError("sec: troppi tentativi " + url)


def salva(d, f):
    """Scrittura intera o niente: l'ambiente a volte si riavvia."""
    p = f.with_suffix(".parziale")
    d.to_parquet(p, index=False, compression="zstd")
    p.rename(f)
