"""Prova 311: percorsi e richieste (SEC una ogni 2 secondi, Alpaca 20 al minuto). Solo dati fino al 31/12/2024."""
import time
from pathlib import Path
import requests

QUI = Path(__file__).resolve().parent
RICERCA = QUI.parent
DATI = RICERCA / "dati" / "p311"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
_ultimo = {}


def _aspetta(chi, passo):
    time.sleep(max(0.0, _ultimo.get(chi, 0) + passo - time.time()))
    _ultimo[chi] = time.time()


def sec(url):
    for k in range(6):
        _aspetta("sec", 2.0)
        r = requests.get(url, headers=UA, timeout=90)
        if r.status_code == 200:
            return r
        if r.status_code == 404:
            return None
        time.sleep(10 * (k + 1))
    raise RuntimeError(f"SEC {r.status_code} {url}")


def alpaca(percorso, par):
    for k in range(8):
        _aspetta("alpaca", 3.1)
        r = requests.get("https://data.alpaca.markets" + percorso, params=par, timeout=90)
        if r.status_code == 429:
            time.sleep(20)
            continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError("alpaca")
