"""Richieste alla SEC: al massimo una ogni 2 secondi, programma generico."""
import time, requests

UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
S = requests.Session(); S.headers.update(UA)
_ultima = [0.0]


def prendi(url, tentativi=7, timeout=90, **kw):
    """Rende la risposta, o None se il file non c'è (403/404 «non trovato»). Si ferma se la SEC blocca."""
    for k in range(tentativi):
        time.sleep(max(0.0, _ultima[0] + 2.05 - time.time()))
        try:
            r = S.get(url, timeout=timeout, **kw)
        except requests.RequestException:
            _ultima[0] = time.time(); time.sleep(10 * (k + 1)); continue
        _ultima[0] = time.time()
        if r.status_code == 200:
            return r
        if r.status_code == 404 or (r.status_code == 403 and "AccessDenied" in r.text[:500]):
            return None
        if r.status_code in (403, 429):
            if k == tentativi - 1:
                raise RuntimeError(f"SEC blocca: {r.status_code} su {url}")
            time.sleep(60 * (k + 1)); continue
        time.sleep(10 * (k + 1))
    raise RuntimeError(f"SEC non risponde su {url}")


def righe_indice(testo):
    """Le sole righe UPLOAD e CORRESP di un form.idx: (modulo, società, cik, data scritta, file)."""
    fuori = []
    for r in testo.splitlines():
        if r.startswith("UPLOAD ") or r.startswith("CORRESP "):
            p = r.split()
            fuori.append((p[0], " ".join(p[1:-3]), int(p[-3]), p[-2], p[-1]))
    return fuori
