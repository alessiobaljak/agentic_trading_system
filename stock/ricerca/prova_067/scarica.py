"""Prova 67: scarico della pagina Wikipedia «Historical components of the S&P 500» in versione testo (una sola richiesta, agente «ricerca-azioni/1.0»,
NON l'API pageviews). Salva dati/p67_wikipedia_sp500.txt e dati/p67_wikipedia_sp500.ora.txt (ora dello scarico). Se il file esiste non si riscarica.
I prezzi mancanti dei titoli dei cambi si scaricano con `prezzi_mancanti` (barre_alpaca / _barre_molti di dati_comuni, tagliati al 31/12/2024 dal vault).
    python3 -m stock.ricerca.prova_067.scarica pagina
    python3 -m stock.ricerca.prova_067.scarica prezzi
"""
from __future__ import annotations

import sys
from datetime import datetime, timezone

import requests

from stock.ricerca.dati_comuni import DATI

URL = "https://en.wikipedia.org/w/index.php?title=Historical_components_of_the_S%26P_500&action=raw"
AGENTE = {"User-Agent": "ricerca-azioni/1.0"}
PAGINA = DATI / "p67_wikipedia_sp500.txt"
ORA = DATI / "p67_wikipedia_sp500.ora.txt"


def pagina() -> str:
    if PAGINA.exists():
        return PAGINA.read_text(encoding="utf-8")
    r = requests.get(URL, headers=AGENTE, timeout=120)
    r.raise_for_status()
    PAGINA.write_text(r.text, encoding="utf-8")
    ORA.write_text(datetime.now(timezone.utc).isoformat(timespec="seconds") + f" stato {r.status_code} byte {len(r.content)}\n", encoding="utf-8")
    return r.text


if __name__ == "__main__":
    if sys.argv[1:2] == ["pagina"]:
        t = pagina(); print(len(t), "caratteri")
