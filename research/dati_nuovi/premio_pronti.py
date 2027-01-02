"""Il premio del perpetuo (orario) e il volume a pronti (giornaliero) di **tutti** i contratti in USDT dell'archivio pubblico di Binance, senza nessun elenco scelto guardando la storia (2 gennaio 2027).

In casa (`research/data/p6g/`) i due dati c'erano solo per le monete passate almeno una volta fra le 100 più scambiate: chi mancava mancava perché non era mai diventato grande, e questo allora non si sapeva
(revisione della prova 383, `audits/reports/2027-01-02-PROVA_383.md`). Qui si scaricano i file che in casa non ci sono, in una cartella a parte: i dati vecchi non si toccano, così le prove vecchie tornano uguali.
Si legge con `lettori.premio_completo(pan)` e `lettori.pronti_completi(pan)`, che si fermano se in casa manca un file che nell'archivio esiste.

    python3 -m research.dati_nuovi.premio_pronti            # riprende da dove era; scrive anche l'elenco dell'archivio in copertura/premio_pronti.json.gz
"""
from __future__ import annotations

import gzip
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from research.programma5.strumenti.scarico import elenca
from research.programma5.strumenti.universo import simboli
from research.programma6 import scarico_giorni as sg
from research.programma6.scarico_spot import nomi_a_pronti

CASA = sg.DATI                                                            # research/data/p6g/<SIMBOLO>/{premio_mesi,spot}
QUI = sg.RADICE / "research" / "data" / "nuovi" / "premio_pronti"         # <SIMBOLO>/{premio_mesi,spot}
ELENCO = Path(__file__).parent / "copertura" / "premio_pronti.json.gz"    # {simbolo: {premio_mesi: [mesi e giorni], spot: [mesi e giorni], nome_spot: «…»}}


def _quando(nome: str) -> str:
    """«2024-07» di un file mensile, «2026-12-05» di uno giornaliero (i mesi che il file mensile non hanno ancora)."""
    return re.search(r"-(\d{4}-\d{2}(-\d{2})?)\.zip$", nome)[1]


def file_di(simbolo: str, tipo: str) -> dict:
    """{mese o giorno: file} già in casa, interi (con l'impronta controllata), nelle due cartelle."""
    return {_quando(f.name): f for c in (QUI, CASA) for f in (c / simbolo / tipo).glob("*.zip") if f.with_suffix(".zip.ok").exists()}


def _chiavi(dove: str, nome: str, passo: str) -> dict:
    """{mese o giorno: file dell'archivio}: i mensili e, dopo l'ultimo mensile, i giornalieri."""
    mensili = {_quando(k): k for k in elenca(f"data/{dove.replace('*', 'monthly')}/{nome}/{passo}/")}
    coda = sg._giornalieri(f"data/{dove.replace('*', 'daily')}/{nome}/{passo}/{nome}-{passo}", max(mensili, default=""))
    return mensili | {_quando(k): k for k in coda}


def uno(s: str) -> dict:
    premio = _chiavi("futures/um/*/premiumIndexKlines", s, "1h")
    nome, pronti = "", {}
    for n in nomi_a_pronti(s):
        pronti = _chiavi("spot/*/klines", n, "1d")
        if pronti:
            nome = n
            break
    for tipo, mesi in (("premio_mesi", premio), ("spot", pronti)):
        ci_sono = file_di(s, tipo)
        with ThreadPoolExecutor(6) as ex:
            list(ex.map(lambda m: sg._scarica(mesi[m], QUI / s / tipo), [m for m in mesi if m not in ci_sono]))
    return {"premio_mesi": sorted(premio), "spot": sorted(pronti), "nome_spot": nome}


def main() -> int:
    tutti, ris, errori = [s for s in simboli() if sg.ammesso(s)], {}, []
    print(f"{len(tutti)} contratti", flush=True)

    def prova(s):
        try:
            return uno(s)
        except Exception as e:                                             # rete: la moneta si riprende al giro dopo
            errori.append((s, repr(e)[:100]))
    with ThreadPoolExecutor(4) as ex:
        for i, (s, r) in enumerate(zip(tutti, ex.map(prova, tutti)), 1):
            if r:
                ris[s] = r
            if i % 50 == 0:
                print(i, s, flush=True)
    if errori:
        print(f"INCOMPLETO: {len(errori)} errori, rilanciare", errori[:5])
        return 2
    ELENCO.write_bytes(gzip.compress(json.dumps(ris, sort_keys=True, separators=(",", ":")).encode(), mtime=0))
    print("FINITO", len(ris), "contratti; senza premio", sum(not r["premio_mesi"] for r in ris.values()), "senza coppia a pronti", sum(not r["spot"] for r in ris.values()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
