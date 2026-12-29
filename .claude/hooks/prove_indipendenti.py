#!/usr/bin/env python3
"""La regola di pietra nel codice (il proprietario, 29 dicembre 2026: «le nuove strategie non possono assolutamente vedere gli anni ed i risultati delle
altre strategie»; `research/VAULT.md`). Hook PreToolUse su Bash, Read, Grep e Glob: vale solo quando a chiamare è chi scrive le idee nuove
(`agent_type` = strategy-scout) e ferma la lettura dei risultati delle altre strategie. Gli altri agenti e la sessione principale non sono toccati.
Un ingresso illeggibile non blocca niente (come gli altri hook)."""
from __future__ import annotations

import json
import re
import sys

CHI = {"strategy-scout"}
_VIETATI = [
    r"RISULTATI_", r"risultati_", r"vault_", r"aperture\.json", r"\baudits\b", r"\bgate2\b", r"\ballocazione\b", r"research/trials", r"REGISTRO\.md", r"research/INDEX",
    r"--(prova|riepilogo|cerca)\b", r"storico_mesi", r"MISURA", r"andremo_live", r"leve_di_profitto", r"state\.md", r"SESSION_STATE", r"CONFRONTO", r"ops/results",
    r"scout/idee_", r"idee/LOG", r"programma5/(STATO|avanti|idee)", r"MIGLIORARE_", r"misure_(f5|g1)", r"paper/PAPER", r"paper\.json",
    # le azioni (il proprietario, 29 dicembre 2026: «valga anche per la sessione delle stock»)
    r"ELENCO_PROVE", r"stock/revisioni", r"stock/STATO", r"stock/backlog", r"stock/(paper|demo\w*)/", r"PROPOSTE_SCOUT", r"CHIUSO_TUTTE", r"CONTROLLO_ESAME", r"PROPOSTA_ANNI",
    r"prova_\d+/(?!REGOLE\.md|[\w/]*\.py\b)",
]
_LARGHE = re.compile(r"\b(rg|find|git\s+(log|show|grep))\b|\bgrep\b")       # una ricerca larga nel repository mostra i risultati di tutti
_UN_FILE_DI_CODICE = re.compile(r"\bgrep\b(?![^|;&]*\s-\w*[rR])[^|;&]*\.py\s*($|[|;&])")   # lecita: grep in un file .py, senza -r


def _larga(comando: str) -> bool:
    return any(_LARGHE.search(p) and not _UN_FILE_DI_CODICE.search(p) for p in re.split(r"&&|\|\||;|\n", comando)
               if _LARGHE.search(p.split("|")[0]))


def motivo(dati: dict) -> str:
    if str(dati.get("agent_type") or "") not in CHI:
        return ""
    strumento, x = str(dati.get("tool_name") or ""), dict(dati.get("tool_input") or {})
    if strumento == "Bash":
        testi, larga = [str(x.get("command") or "")], _larga(str(x.get("command") or ""))
    elif strumento in ("Read", "Grep", "Glob"):
        testi = [str(x.get(k) or "") for k in ("file_path", "path", "glob")] + ([str(x.get("pattern") or "")] if strumento == "Glob" else [])
        larga = strumento == "Grep" and not re.search(r"\.(py|json|md|html|txt|csv)$", str(x.get("path") or ""))
    else:
        return ""
    if larga or any(re.search(p, t) for p in _VIETATI for t in testi):
        return ("chi scrive un'idea nuova non vede i risultati delle altre strategie (regola di pietra, research/VAULT.md). Per i doppioni usa "
                "`python3 -m research.src.registro --doppioni <parola>`; non cercare un'altra strada")
    return ""


def main() -> int:
    try:
        m = motivo(json.load(sys.stdin))
    except Exception:  # noqa: BLE001
        return 0
    if m:
        print(f"[prove_indipendenti] bloccato: {m}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
