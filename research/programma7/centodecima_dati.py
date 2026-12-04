"""Prova 172 (CENTODECIMA.md, chiusura delle ambiguita', punto 3): scarico di funding e candele giornaliere di Hyperliquid per le monete
senza abbinato su Binance (l'elenco e' `senza_abbinamento` di `research/data/centounesima/abbinati.json`, scritto dalla prova 163).
Solo l'interfaccia pubblica gratuita di Hyperliquid. Non calcola nessun rendimento. Riprende dai file gia' scaricati.
Stessi invii della prova 163 (fundingHistory a pagine di 500 ore, candleSnapshot 1d), stessa pausa, senza candele orarie e senza Binance.
Dati in research/data/centodecima/ (fuori da git).

Uso: python3 -m research.programma7.centodecima_dati [--minuti 55]
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from research.programma7 import centounesima_dati as d63

QUI = Path(__file__).parent
DATI = QUI.parent / "data" / "centodecima"
ELENCO = d63.DATI / "abbinati.json"


def elenco() -> list:
    return json.loads(ELENCO.read_text())["senza_abbinamento"]


def stato(n: str) -> str:
    f = DATI / "hl_funding" / f"{n}.json"
    c = DATI / "hl_candele" / f"{n}_1d.json"
    ok_f = f.exists() and json.loads(f.read_text()).get("completo", False)
    return "completa" if (ok_f and c.exists()) else "da_fare"


def scarica(minuti: float) -> None:
    t_fine = time.time() + 60 * minuti
    nomi = elenco()
    (DATI / "hl_funding").mkdir(parents=True, exist_ok=True); (DATI / "hl_candele").mkdir(parents=True, exist_ok=True)
    esiti = {}
    for n in nomi:
        if stato(n) == "completa":
            esiti[n] = "gia"
            continue
        if time.time() > t_fine:
            esiti[n] = "tempo"
            continue
        # le funzioni della prova 163 scrivono in d63.DATI: si cambia solo la cartella, il resto e' identico
        vecchio = d63.DATI
        d63.DATI = DATI
        try:
            ec = d63.hl_candele(n, "1d")
            ef = d63.hl_funding(n, t_fine)
        finally:
            d63.DATI = vecchio
        esiti[n] = f"candele {ec}; funding {ef}"
        print(n, esiti[n], flush=True)
    riepilogo = {}
    for n in nomi:
        f = DATI / "hl_funding" / f"{n}.json"
        c = DATI / "hl_candele" / f"{n}_1d.json"
        r = json.loads(f.read_text())["righe"] if f.exists() else []
        cc = json.loads(c.read_text())["candele"] if c.exists() else []
        riepilogo[n] = {"stato": stato(n), "funding_righe": len(r), "candele_1d": len(cc),
                        "prima_candela": time.strftime("%Y-%m-%d", time.gmtime(cc[0][0] / 1000)) if cc else None,
                        "ultima_candela": time.strftime("%Y-%m-%d", time.gmtime(cc[-1][0] / 1000)) if cc else None}
    (QUI / "risultati_centodecima").mkdir(exist_ok=True)
    (QUI / "risultati_centodecima" / "scarico_22_monete.json").write_text(json.dumps(riepilogo, indent=1))
    mancanti = [n for n in nomi if stato(n) != "completa"]
    print(f"complete {len(nomi) - len(mancanti)} su {len(nomi)}; non scaricate: {mancanti}; 429: {d63.PAUSA['n429']}")


if __name__ == "__main__":
    mn = float(sys.argv[sys.argv.index("--minuti") + 1]) if "--minuti" in sys.argv else 55.0
    scarica(mn)
