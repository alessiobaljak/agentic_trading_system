"""Scaricare un file pubblico e gratuito (senza chiave) una volta sola e tenerlo FUORI dal repository, nella cartella dei dati
(`archivio.cartella_dati()`, come i prezzi): `<cartella dati>/<sottocartella>/<nome>`. Lo usano i caricatori del banco di prova del lotto
4b (`sorprese_fed.py`, `sloos.py`, `margine.py`, `french.py`) con `scarica_e_leggi`: il file entra nella cache solo dopo che il loro
lettore l'ha letto senza errori, e un file della cache che non si legge si cancella. Chi legge il file toglie da solo quello che viene dal
1° gennaio 2025 in poi (il periodo chiuso): qui si scarica il file com'è.
"""
from __future__ import annotations

import time
from collections.abc import Callable
from pathlib import Path
from typing import TypeVar

import requests

from stock.dati.archivio import cartella_dati

UA = {"User-Agent": "stock-research (dati pubblici)"}
PROVE = 4
T = TypeVar("T")


def percorso(sottocartella: str, nome: str) -> Path:
    p = cartella_dati() / sottocartella
    p.mkdir(parents=True, exist_ok=True)
    return p / nome


def dalla_rete(url: str, intestazioni: dict | None = None, prove: int = PROVE) -> bytes:
    """Il contenuto del file dalla rete (fino a `prove` volte, con l'attesa che raddoppia), senza scriverlo da nessuna parte. Se la rete
    non risponde il programma si ferma con un messaggio chiaro: il banco non va avanti senza i dati della scheda."""
    ultimo = ""
    for n in range(prove):
        try:
            r = requests.get(url, headers=intestazioni or UA, timeout=120)
            if r.status_code == 200 and r.content:
                return r.content
            ultimo = f"risposta {r.status_code}"
        except requests.RequestException as e:
            ultimo = f"{type(e).__name__}: {str(e)[:120]}"
        if n + 1 < prove:
            time.sleep(2 ** (n + 1))
    raise SystemExit(f"dati pubblici: {url} non risponde dopo {prove} prove ({ultimo}). Il calcolo non va avanti senza: rilanciare il "
                     "lavoro.")


def scarica_e_leggi(url: str, sottocartella: str, nome: str, lettore: Callable[[bytes], T], intestazioni: dict | None = None,
                    prove: int = PROVE) -> T:
    """Quello che `lettore` legge dal file (revisione dell'8 dicembre 2026: nella cache entra solo un file letto senza errori). Dalla
    cartella dei dati se c'è già: se il lettore non lo legge, il file si cancella (il lancio dopo lo riscarica) e l'errore passa a chi
    chiama. Altrimenti dalla rete (`dalla_rete`): il file si scrive nella cache solo dopo che il lettore l'ha letto senza errori (una pagina
    HTML al posto dell'xlsx, per esempio, non resta nella cache e non blocca i lanci dopo)."""
    p = percorso(sottocartella, nome)
    if p.exists() and p.stat().st_size > 0:
        try:
            return lettore(p.read_bytes())
        except Exception:
            p.unlink(missing_ok=True)
            raise
    contenuto = dalla_rete(url, intestazioni, prove)
    out = lettore(contenuto)                              # se non si legge, l'errore passa e la cache resta vuota
    parziale = p.with_name(p.name + ".parziale")
    parziale.write_bytes(contenuto)
    parziale.replace(p)                                   # tutto il file o niente
    return out


def scarica(url: str, sottocartella: str, nome: str, intestazioni: dict | None = None, prove: int = PROVE) -> bytes:
    """Il contenuto del file, dalla cartella dei dati se c'è già, altrimenti dalla rete, senza controllarlo: i caricatori del banco usano
    `scarica_e_leggi`, che tiene nella cache solo un file letto senza errori."""
    return scarica_e_leggi(url, sottocartella, nome, lambda b: b, intestazioni, prove)
