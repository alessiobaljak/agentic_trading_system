"""Prova 308: percorsi e richieste alla SEC (al massimo una ogni 2,1 secondi)."""
import time
from pathlib import Path
import pandas as pd, requests

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_308")
RIC = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
D = RIC / "p308"
FINE = pd.Timestamp("2024-12-31")
NY = "America/New_York"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
FTS = "https://efts.sec.gov/LATEST/search-index"
ULTIMA = [0.0]


def chiedi(url, params=None):
    """Risposta, o None se la pagina non esiste."""
    for giro in range(30):
        time.sleep(max(0, ULTIMA[0] + 2.1 - time.time()))
        try:
            r = requests.get(url, params=params, headers=UA, timeout=60)
        except requests.RequestException:
            ULTIMA[0] = time.time(); time.sleep(20); continue
        ULTIMA[0] = time.time()
        if r.status_code == 200:
            return r
        if r.status_code == 404:
            return None
        if r.status_code in (429, 403):
            print("SEC: troppe richieste, aspetto 10 minuti", r.status_code, flush=True); time.sleep(600); continue
        print("SEC", r.status_code, flush=True); time.sleep(15)
    raise SystemExit("SEC non disponibile: " + url)
