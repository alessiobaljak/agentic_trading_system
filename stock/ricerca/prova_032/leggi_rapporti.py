"""Prova 32: legge i rapporti P scaricati (dati/p32_rapporti_<anno>.zip) e scrive le righe [ST] e il controllo del dato.
Lancio: python3 -m stock.ricerca.prova_032.leggi_rapporti [anno ...]   (senza anni: tutti quelli con lo zip completo)
Scrive: dati/p32_righe_<anno>.csv.gz (una riga per operazione letta, tutti i tipi di titolo), dati/p32_stato_<anno>.csv (una riga per rapporto
dell'indice: con testo / scansionato / mancante) e, con --controllo, risultati/controllo_dati.md (parte dei rapporti; i simboli senza prezzi
si aggiungono dopo da `prova.py`)."""
from __future__ import annotations

import csv
import gzip
import subprocess
import sys
import zipfile
from pathlib import Path

from stock.ricerca.prova_032 import scarica_rapporti as sc
from stock.ricerca.prova_032.lettore_ptr import parse_ptr_text

DATI = sc.DATI
MIN_CARATTERI = 200
CAMPI = ["doc_id", "anno_zip", "owner", "asset", "ticker", "asset_type", "type", "date", "notified", "amount_low", "amount_high"]


def testo_pdf(dati: bytes) -> str:
    out = subprocess.run(["pdftotext", "-layout", "-", "-"], input=dati, capture_output=True, timeout=120)
    return out.stdout.decode("utf-8", "replace") if out.returncode == 0 else ""


def stato_testo(t: str) -> str:
    """'testo' se il PDF ha testo leggibile; 'scansionato' se e' un'immagine (quasi niente testo)."""
    n = len("".join(t.split()))
    return "testo" if n >= MIN_CARATTERI and ("Filing ID" in t or "Name:" in t or "Transaction" in t) else "scansionato"


def leggi_anno(anno: int) -> dict:
    fz = DATI / f"p32_rapporti_{anno}.zip"
    righe_idx = [r for r in sc.indice(anno) if r["depositato"] and r["depositato"] <= sc.FINE]
    stati, righe = [], []
    with zipfile.ZipFile(fz) as z:
        presenti = set(z.namelist())
        for r in righe_idx:
            nome = f"{r['doc_id']}.pdf"
            if nome not in presenti:
                stati.append({"doc_id": r["doc_id"], "stato": "mancante", "righe": 0, "righe_st": 0})
                continue
            t = testo_pdf(z.read(nome))
            st = stato_testo(t)
            n = ns = 0
            if st == "testo":
                for x in parse_ptr_text(t)["rows"]:
                    n += 1
                    if x.get("asset_type") == "ST":
                        ns += 1
                    righe.append({"doc_id": r["doc_id"], "anno_zip": anno, "owner": x["owner"], "asset": x["asset"], "ticker": x["ticker"] or "",
                                  "asset_type": x["asset_type"] or "", "type": x["type"], "date": x["date"], "notified": x["notified"],
                                  "amount_low": x["amount_low"] if x["amount_low"] is not None else "",
                                  "amount_high": x["amount_high"] if x["amount_high"] is not None else ""})
            stati.append({"doc_id": r["doc_id"], "stato": st, "righe": n, "righe_st": ns})
    with gzip.open(DATI / f"p32_righe_{anno}.csv.gz", "wt", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPI)
        w.writeheader()
        w.writerows(righe)
    with (DATI / f"p32_stato_{anno}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["doc_id", "stato", "righe", "righe_st"])
        w.writeheader()
        w.writerows(stati)
    return {"anno": anno, "rapporti_p": len(righe_idx), "con_testo": sum(s["stato"] == "testo" for s in stati),
            "scansionati": sum(s["stato"] == "scansionato" for s in stati), "mancanti": sum(s["stato"] == "mancante" for s in stati),
            "con_testo_senza_righe": sum(s["stato"] == "testo" and s["righe"] == 0 for s in stati),
            "righe": len(righe), "righe_st": sum(x["asset_type"] == "ST" for x in righe)}


if __name__ == "__main__":
    anni = [int(a) for a in sys.argv[1:] if a.isdigit()] or list(range(2015, 2025))
    for a in anni:
        print(leggi_anno(a), flush=True)
