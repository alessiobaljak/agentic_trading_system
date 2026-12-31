#!/usr/bin/env python3
"""L'installatore esegue e basta (il proprietario, 31 dicembre 2026: «non può da solo decidere di installare rimuovere o altre cose»). Hook PreToolUse: vale solo quando a chiamare è l'agente `installer` e lascia
passare tre comandi soli, quelli di `scripts/ordina_installazione.py`, più le letture. Gli altri agenti e la sessione principale non sono toccati. Un ingresso illeggibile non blocca niente (come gli altri hook)."""
from __future__ import annotations

import json
import re
import sys

PERMESSI = re.compile(r"python3 -m scripts\.ordina_installazione --(controlla|esegui|esito)( 2>&1)?")
LETTURE = {"Read", "Grep", "Glob", "SubagentHandback"}


def motivo(ingresso: dict) -> str:
    """Perché si blocca, o testo vuoto."""
    if ingresso.get("agent_type") != "installer":
        return ""
    strumento = ingresso.get("tool_name", "")
    if strumento in LETTURE:
        return ""
    comando = str((ingresso.get("tool_input") or {}).get("command") or "").strip()
    if strumento == "Bash" and PERMESSI.fullmatch(comando):
        return ""
    return ("L'installatore esegue solo l'ordine già scritto: python3 -m scripts.ordina_installazione --controlla, --esegui o --esito, uno per volta. "
            "Tutto il resto lo riporta alla sessione principale.")


if __name__ == "__main__":
    try:
        perche = motivo(json.load(sys.stdin))
    except Exception:  # noqa: BLE001
        sys.exit(0)
    if perche:
        print(perche, file=sys.stderr)
        sys.exit(2)
