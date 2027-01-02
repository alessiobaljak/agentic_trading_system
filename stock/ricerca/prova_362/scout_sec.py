"""Richieste alla SEC: una ogni 2,5 secondi; su 429 si aspetta 4 minuti, al massimo 2 volte."""
import time, requests

H = {"User-Agent": "ricerca-azioni contatto@example.com"}
_ultima = [0.0]


def prendi(url):
    for giro in range(3):
        time.sleep(max(0, 2.5 - (time.time() - _ultima[0])))
        r = requests.get(url, headers=H, timeout=120)
        _ultima[0] = time.time()
        if r.status_code != 429:
            r.raise_for_status()
            return r
        print("429 dalla SEC, aspetto 4 minuti", flush=True)
        time.sleep(240)
    r.raise_for_status()
