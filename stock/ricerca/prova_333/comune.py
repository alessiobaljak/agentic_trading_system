"""Prova 333: percorsi, diario e richieste alla SEC (al massimo una ogni 2 secondi). Nessun rendimento."""
import time, fcntl
from pathlib import Path
import pandas as pd, requests

QUI = Path(__file__).resolve().parent
DATI = QUI.parent / "dati"; D = DATI / "p333"; TMP = D / "tmp"
FINE = pd.Timestamp("2024-12-31")
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
S = requests.Session(); S.headers.update(UA)


def diario(*a):
    with open(D / "scarico.log", "a") as h: h.write(f"{pd.Timestamp.now('UTC'):%F %T} " + " ".join(map(str, a)) + "\n")


def apri(url):
    """Risposta in flusso; None se non si riesce. Il lucchetto su file tiene il ritmo anche fra due programmi di questa prova."""
    for k in range(6):
        TMP.mkdir(parents=True, exist_ok=True)
        with open(TMP / "ritmo", "a+") as h:
            fcntl.flock(h, fcntl.LOCK_EX); h.seek(0)
            ultimo = float(h.read() or 0)
            attesa = ultimo + 2.05 - time.time()
            if attesa > 0: time.sleep(attesa)
            h.seek(0); h.truncate(); h.write(str(time.time()))
        try:
            r = S.get(url, timeout=(15, 120), stream=True)
        except (requests.RequestException, OSError):
            time.sleep(5 * (k + 1)); continue
        if r.status_code in (200, 404): return r
        diario("risposta", r.status_code, url); r.close(); time.sleep(600 if r.status_code in (403, 429) else 5 * (k + 1))
    return None
