"""Legge pagine pubbliche (comunicati di FTSE Russell) senza salvare nulla: stampa codice, lunghezza e le righe che contengono le parole cercate.
Uso: python3 -m stock.ricerca.prova_253.leggi_web <indirizzo> <espressione> [numero di pezzi]"""
import html
import re
import sys

import requests


def testo(u):
    r = requests.get(u, headers={"User-Agent": "Mozilla/5.0 (compatible; ricerca-azioni)"}, timeout=40)
    t = r.text
    t = re.sub(r"(?s)<(script|style).*?</\1>", " ", t)
    t = re.sub(r"<[^>]+>", " ", t)
    return r.status_code, re.sub(r"\s+", " ", html.unescape(t))


if __name__ == "__main__":
    u, k = sys.argv[1], sys.argv[2]
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 6
    try:
        c, t = testo(u)
    except Exception as e:
        sys.exit(f"errore {type(e).__name__}: {str(e)[:120]}")
    print("codice", c, "lunghezza", len(t))
    fine = -1
    for m in re.finditer(k, t, flags=re.I):
        if m.start() < fine:
            continue
        fine = m.start() + 200
        print("*", t[max(0, m.start() - 100):fine])
        n -= 1
        if n == 0:
            break
