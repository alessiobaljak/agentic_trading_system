"""Gli anni di giudizio della ricerca nei dati delle azioni (2021-2024): le stesse letture di `anni_di_ricerca`, fino al 31 dicembre 2024.

Si aprono **una volta sola per prova**, da un ricercatore diverso da quello che ha cercato, e solo se le ricette congelate (`prova_NNN/RICETTE.md`) e il loro programma sono già salvati in git e non più toccati:

    from stock.ricerca import dati_di_giudizio as dg
    dati = dg.apri(372)               # errore se le ricette non sono salvate; segna l'apertura in prova_372/GIUDIZIO.json
    import ricette; ricette.conto(dati, "2016-01-01", "2024-12-31")

Il 2025-2026 resta chiuso (`vault.py`).
"""
from __future__ import annotations

import datetime as dt
import json
import subprocess

from stock.ricerca.anni_di_ricerca import QUI, Dati

FINE = "2024-12-31"


class RicetteNonSalvate(RuntimeError):
    """Le ricette vanno congelate e salvate prima di guardare gli anni di giudizio."""


def salvato(percorso) -> bool:
    """Vero se il file è in git e uguale a quello salvato."""
    dentro = subprocess.run(["git", "ls-files", "--error-unmatch", str(percorso)], cwd=QUI, capture_output=True).returncode == 0
    return dentro and subprocess.run(["git", "status", "--porcelain", "--", str(percorso)], cwd=QUI, capture_output=True, text=True).stdout.strip() == ""


def apri(prova: int) -> Dati:
    cartella = QUI / f"prova_{prova:03d}"
    for nome in ("RICETTE.md", "ricette.py"):
        f = cartella / nome
        if not f.exists() or not salvato(f):
            raise RicetteNonSalvate(f"{f}: manca, o non è salvato com'è adesso")
    segno = cartella / "GIUDIZIO.json"
    volte = json.loads(segno.read_text(encoding="utf-8")) if segno.exists() else []
    volte.append(dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
    segno.write_text(json.dumps(volte, indent=1), encoding="utf-8")          # ogni apertura resta scritta: il revisore vede quante sono state
    return Dati(FINE)
