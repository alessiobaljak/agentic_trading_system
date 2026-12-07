"""Scaricare un file pubblico e gratuito (senza chiave) una volta sola e tenerlo FUORI dal repository, nella cartella dei dati
(`archivio.cartella_dati()`, come i prezzi): `<cartella dati>/<sottocartella>/<nome>`. Lo usano i caricatori del banco di prova del lotto
4b (`sorprese_fed.py`, `sloos.py`, `margine.py`, `french.py`). Chi legge il file toglie da solo quello che viene dal 1° gennaio 2025 in
poi (il periodo chiuso): qui si scarica il file com'è, senza guardarlo.
"""
from __future__ import annotations

import time
from pathlib import Path

import requests

from stock.dati.archivio import cartella_dati

UA = {"User-Agent": "stock-research (dati pubblici)"}
PROVE = 4


def percorso(sottocartella: str, nome: str) -> Path:
    p = cartella_dati() / sottocartella
    p.mkdir(parents=True, exist_ok=True)
    return p / nome


def scarica(url: str, sottocartella: str, nome: str, intestazioni: dict | None = None, prove: int = PROVE) -> bytes:
    """Il contenuto del file: dalla cartella dei dati se c'è già, altrimenti dalla rete (fino a `prove` volte, con l'attesa che
    raddoppia). Se la rete non risponde il programma si ferma con un messaggio chiaro: il banco non va avanti senza i dati della scheda."""
    p = percorso(sottocartella, nome)
    if p.exists() and p.stat().st_size > 0:
        return p.read_bytes()
    ultimo = ""
    for n in range(prove):
        try:
            r = requests.get(url, headers=intestazioni or UA, timeout=120)
            if r.status_code == 200 and r.content:
                p.write_bytes(r.content)
                return r.content
            ultimo = f"risposta {r.status_code}"
        except requests.RequestException as e:
            ultimo = f"{type(e).__name__}: {str(e)[:120]}"
        if n + 1 < prove:
            time.sleep(2 ** (n + 1))
    raise SystemExit(f"dati pubblici: {url} non risponde dopo {prove} prove ({ultimo}). Il calcolo non va avanti senza: rilanciare il "
                     "lavoro.")
