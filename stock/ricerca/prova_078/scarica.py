"""Prova 78: scarico delle pagine Wikipedia dei cambi dell'S&P 400 e dell'S&P 600 in versione testo (una richiesta per pagina, agente «ricerca-azioni/1.0»,
NON l'API pageviews). Salva dati/p78_wikipedia_sp400.txt e p78_wikipedia_sp600.txt, con l'ora dello scarico in .ora.txt. Se il file esiste non si riscarica.
    python3 -m stock.ricerca.prova_078.scarica pagine
"""
from __future__ import annotations

import sys
from datetime import datetime, timezone

import requests

from stock.ricerca.dati_comuni import DATI

AGENTE = {"User-Agent": "ricerca-azioni/1.0"}
PAGINE = {"400": "List_of_S%26P_400_companies", "600": "List_of_S%26P_600_companies"}


def pagina(indice: str) -> str:
    f = DATI / f"p78_wikipedia_sp{indice}.txt"
    if f.exists():
        return f.read_text(encoding="utf-8")
    r = requests.get(f"https://en.wikipedia.org/w/index.php?title={PAGINE[indice]}&action=raw", headers=AGENTE, timeout=120)
    r.raise_for_status()
    f.write_text(r.text, encoding="utf-8")
    f.with_suffix(".ora.txt").write_text(datetime.now(timezone.utc).isoformat(timespec="seconds") + f" stato {r.status_code} byte {len(r.content)}\n", encoding="utf-8")
    return r.text


if __name__ == "__main__":
    if sys.argv[1:2] == ["pagine"]:
        for i in PAGINE:
            print(i, len(pagina(i)), "caratteri")
