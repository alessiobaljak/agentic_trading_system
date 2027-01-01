"""Prova 319: richieste alla SEC, al massimo una ogni 2 secondi in tutto."""
import time
import requests

UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
_ultimo = [0.0]


def get(url, prove=6):
    for k in range(prove):
        attesa = _ultimo[0] + 2.05 - time.time()
        if attesa > 0: time.sleep(attesa)
        _ultimo[0] = time.time()
        try:
            r = requests.get(url, headers=UA, timeout=(15, 90))
        except (requests.RequestException, OSError):
            time.sleep(5 * (k + 1)); continue
        if r.status_code == 404: return r
        if r.status_code == 200 and ("search-index" not in url or "hits" in r.text[:2000]): return r
        time.sleep(120 if r.status_code in (403, 429) else 5 * (k + 1))
    return None
