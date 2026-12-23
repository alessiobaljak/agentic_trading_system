"""Prova 159: il calcolo dei rendimenti. Si rifiuta di partire se il passo 0 non è passato (REGOLE.md). Il passo 0 non è passato
(23 dicembre 2026), quindi il calcolo delle 5 versioni e dei controlli NON è stato scritto né eseguito.

    python3 -m stock.ricerca.prova_159.prova
"""
from __future__ import annotations

import json
from pathlib import Path

ESITO = Path(__file__).resolve().parent / "risultati" / "controllo_date_esito.json"


class NonMisurabile(Exception):
    pass


def controlla_passo0(percorso: Path = ESITO) -> None:
    if not percorso.exists() or not json.loads(percorso.read_text()).get("passa"):
        raise NonMisurabile("prova 159 non misurabile: il controllo delle date (passo 0) non è passato; nessun rendimento si calcola")


if __name__ == "__main__":
    controlla_passo0()
    raise NotImplementedError("il calcolo si scrive solo dopo un passo 0 passato")
