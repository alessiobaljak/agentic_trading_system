#!/usr/bin/env python3
"""Lo storico del lavoro degli agenti per la pagina «Agenti» della dashboard (il proprietario, 30 dicembre 2026), dai commit del repository: niente dati nuovi.

Scrive `dashboard/app/data/agenti.json`: `salvataggi = [[istante, commit, titolo, [indizi]], ...]` degli ultimi `GIORNI` giorni, crypto, azioni e forex insieme. Gli
indizi dicono quale agente ha scritto i file del commit (ogni agente ha la sua cartella: `audits/` il revisore, `gate2/` il confronto, ...). Il resto lo
capisce la pagina dal titolo (`app/lib/agenti.ts`), che legge da sola su GitHub i salvataggi più nuovi di questo file, ogni due minuti.

Uso: `python3 dashboard/strumenti/agenti_dati.py` (poche volte: ogni modifica a `dashboard/` fa partire Vercel; basta quando si pubblica altro)."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
FILE = RADICE / "dashboard" / "app" / "data" / "agenti.json"
GIORNI = 10
INDIZI = [
    ("revisore", r"^audits/reports/|^(stock|forex)/revisioni/.*(prov[ae]|strumenti)"),
    ("ordini", r"^reviews/reports/|^stock/revisioni/.*(servizio|demo-notte|demo2-macchina)"),
    ("confronto", r"^gate2/reports/|^stock/revisioni/.*(gate2|confronto|riconcil)"),
    ("allocatore", r"^allocazione/reports/|^stock/revisioni/.*capitale"),
    ("regista", r"^(research|stock|forex)/insieme/(PROVA|RISULTATI|risultati|REGOLE)_"),
    ("scout", r"^research/scout/"),
]


def indizi(file: list[str]) -> list[str]:
    return [nome for nome, r in INDIZI if any(re.search(r, f) for f in file)]


def salvataggi() -> list[list]:
    r = subprocess.run(["git", "log", "--no-merges", f"--since={GIORNI} days ago", "--format=%x01%ct|%h|%an|%s", "--name-only"], cwd=RADICE,
                       capture_output=True, text=True, check=True)
    fuori = []
    for blocco in r.stdout.split("\x01")[1:]:
        testa, _, corpo = blocco.partition("\n")
        t, sha, autore, titolo = testa.split("|", 3)
        if autore == "Claude" or (autore == "ops-agent" and "risposte e battito" in titolo):
            fuori.append([int(t), sha[:7], titolo[:170], indizi([f for f in corpo.splitlines() if f])])
    return sorted(fuori)


def main() -> None:
    s = salvataggi()
    FILE.write_text(json.dumps({"giorni": GIORNI, "salvataggi": s}, ensure_ascii=False, separators=(",", ":")).replace("],[", "],\n["), encoding="utf-8")
    print(len(s), "salvataggi", FILE.stat().st_size, "byte")


if __name__ == "__main__":
    main()
