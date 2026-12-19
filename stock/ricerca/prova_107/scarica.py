"""Prova 107: scarico dei giudizi degli analisti da FMP (piano gratuito), un simbolo per richiesta, con ripresa.

La chiave la aggiunge il proxy dell'ambiente (Network secret, intestazione «apikey»): nessuna chiave in questo file.
Si tengono solo le righe fino al 31/12/2024 (periodo chiuso, `stock/ricerca/vault.py`): quelle dopo si tagliano PRIMA di salvare.
File: stock/ricerca/dati/p107_grades/<SIMBOLO>.json (lista di righe date/gradingCompany/previousGrade/newGrade/action),
stato in p107_grades/_stato.json (richieste fatte, simboli senza dati, primo errore di quota).
Si ferma al primo errore di quota (402 o 429) e riprende al lancio dopo dai simboli mancanti.
Lanciare dalla radice:  python3 -m stock.ricerca.prova_107.scarica
"""
from __future__ import annotations

import json
import time
from datetime import datetime, timezone

import requests

from stock.ricerca import dati_comuni as dc
from stock.ricerca.vault import FINE_SVILUPPO

URL = "https://financialmodelingprep.com/stable/grades"
CARTELLA = dc.DATI / "p107_grades"
STATO = CARTELLA / "_stato.json"
FINE = str(FINE_SVILUPPO.date()) if hasattr(FINE_SVILUPPO, "date") else str(FINE_SVILUPPO)[:10]


def simboli() -> list[str]:
    u = dc.universo_mensile(500)
    u = u[(u["mese"] >= "2016-01-01") & (u["mese"] <= FINE)]
    return sorted(set(u["simbolo"]))


def nome_file(s: str):
    return CARTELLA / f"{s.replace('/', '_')}.json"


def scrivi(percorso, dati) -> None:
    tmp = percorso.with_name(percorso.name + ".tmp")
    tmp.write_text(json.dumps(dati, ensure_ascii=False), encoding="utf-8")
    tmp.rename(percorso)


def main() -> None:
    CARTELLA.mkdir(parents=True, exist_ok=True)
    stato = json.loads(STATO.read_text(encoding="utf-8")) if STATO.exists() else {"richieste": 0, "senza_dati": [], "quota": None}
    tutti = simboli()
    mancanti = [s for s in tutti if not nome_file(s).exists() and s not in stato["senza_dati"]]
    print(f"simboli {len(tutti)}, gia' scaricati {len(tutti) - len(mancanti)}, da fare {len(mancanti)}", flush=True)
    for s in mancanti:
        r = requests.get(URL, params={"symbol": s.replace(".", "-"), "limit": 5000}, timeout=60)
        stato["richieste"] += 1
        if r.status_code == 402 and "'symbol' is not available" in r.text:     # simbolo fuori dal piano gratuito: si segna e si va avanti
            stato.setdefault("non_coperti", []).append(s)
            stato["senza_dati"].append(s)
            scrivi(STATO, stato)
            time.sleep(0.3)
            continue
        if r.status_code in (402, 429):
            stato["quota"] = {"ora": datetime.now(timezone.utc).isoformat(timespec="seconds"), "codice": r.status_code, "testo": r.text[:200]}
            scrivi(STATO, stato)
            print(f"quota raggiunta dopo {stato['richieste']} richieste totali: {r.status_code}", flush=True)
            return
        r.raise_for_status()
        righe = r.json() if r.text.strip() else []
        if not isinstance(righe, list):
            raise RuntimeError(f"{s}: risposta inattesa {str(righe)[:200]}")
        righe = [x for x in righe if str(x.get("date", ""))[:10] <= FINE]       # periodo chiuso: tagliato prima di salvare
        if righe:
            scrivi(nome_file(s), righe)
        else:
            stato["senza_dati"].append(s)
        scrivi(STATO, stato)
        time.sleep(0.3)
    print(f"finito: {len(tutti)} simboli, senza dati {len(stato['senza_dati'])}", flush=True)


if __name__ == "__main__":
    main()
