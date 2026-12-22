"""Prova 148: richieste alla SEC con intestazione generica, una alla volta, con pausa e attesa se la SEC rifiuta."""
import time
import requests

S = requests.Session()
S.headers.update({"User-Agent": "ricerca-azioni contatto@example.com"})
_ultima = [0.0]


def prendi(url: str, pausa: float = 0.5, tentativi: int = 30):
    """Risposta (200 o 404) oppure errore dopo molti rifiuti."""
    for k in range(tentativi):
        time.sleep(max(0.0, _ultima[0] + pausa - time.time()))
        _ultima[0] = time.time()
        try:
            r = S.get(url, timeout=120)
        except requests.RequestException:
            time.sleep(10)
            continue
        if r.status_code in (200, 404):
            return r
        print(r.status_code, "attendo", url[-60:], flush=True)
        time.sleep(60 if r.status_code in (403, 429) else 5)
    raise RuntimeError("la SEC rifiuta: " + url)
