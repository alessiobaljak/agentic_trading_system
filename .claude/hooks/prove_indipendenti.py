#!/usr/bin/env python3
"""La regola di pietra nel codice (il proprietario, 29 dicembre 2026: «le nuove strategie non possono assolutamente vedere gli anni ed i risultati delle
altre strategie»; `research/VAULT.md`). Hook PreToolUse su Bash, Read, Grep e Glob: vale solo quando a chiamare è chi scrive le idee nuove
(`agent_type` = strategy-scout, strategy-scout-azioni o strategy-scout-forex) e ferma la lettura dei risultati delle altre strategie. Gli altri agenti e la sessione principale non sono toccati.
Un ingresso illeggibile non blocca niente (come gli altri hook)."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
CHI = {"strategy-scout", "strategy-scout-azioni", "strategy-scout-forex"}      # uno per settore dal 31 dicembre 2026; il forex dal 1° gennaio 2027
PRIMA_PULITA = 309      # le regole scritte dalla 309 in poi non citano risultati (tests/test_prove_indipendenti.py); quelle di prima sì
_DOCUMENTI = ("research/programma5", "research/programma6", "research/programma7")
_PULITI = {"METODO_PROVE.md", "TRECENTONOVESIMA.md", "TRECENTODECIMA.md"}      # il metodo senza risultati e i due esempi di regole
_VIETATI = [
    r"RISULTATI_", r"risultati_", r"vault_", r"aperture\.json", r"\baudits\b", r"\bgate2\b", r"\ballocazione\b", r"research/trials", r"REGISTRO\.md", r"research/INDEX",
    r"--(prova|riepilogo|cerca)\b", r"storico_mesi", r"MISURA", r"andremo_live", r"leve_di_profitto", r"state\.md", r"SESSION_STATE", r"CONFRONTO", r"ops/results",
    r"scout/idee_", r"idee/LOG", r"programma5/(STATO|avanti|idee)", r"MIGLIORARE_", r"misure_(f5|g1)", r"paper/PAPER", r"paper\.json",
    # le azioni (il proprietario, 29 dicembre 2026: «valga anche per la sessione delle stock»)
    r"ELENCO_PROVE", r"stock/revisioni", r"stock/STATO", r"stock/backlog", r"stock/(paper|demo\w*)/", r"PROPOSTE_SCOUT", r"CHIUSO_TUTTE", r"CONTROLLO_ESAME", r"PROPOSTA_ANNI",
    # buchi segnalati dalla sessione delle azioni il 29 dicembre 2026 (stock/backlog.md), chiusi il 31
    r"PROGRAMMA_OGNI_GIORNO", r"METODO_REVISIONE", r"da_fare_proprietario", r"domande_intermediari", r"stock/(insieme|miglioramenti)\b", r"forex/(insieme|miglioramenti|revisioni|paper|servizio|STATO|backlog)", r"components/(stock|forex)", r"domande/\w+\.json", r"research/insieme",
    r"prova_\d+/(?!REGOLE\.md|[\w/]*\.py\b)",
]
_LARGHE = re.compile(r"\b(rg|find|git\s+(log|show|grep))\b|\bgrep\b")       # una ricerca larga nel repository mostra i risultati di tutti
_UN_FILE_DI_CODICE = re.compile(r"\bgrep\b(?![^|;&]*\s-\w*[rR])[^|;&]*\.py\s*($|[|;&])")   # lecita: grep in un file .py, senza -r


def _senza_testo_incluso(comando: str) -> str:
    """Il comando senza il corpo dei testi inclusi (<<EOF ... EOF): il 30 dicembre 2026 un programma dello scout che contava solo i casi è stato fermato per
    una parola del suo codice. Il corpo resta se può lanciare altri comandi (subprocess, os.system, popen); i nomi vietati si cercano sempre in tutto il testo."""
    def corpo(m):
        return m[0] if re.search(r"subprocess|os\.system|popen|\bexec\b", m[0]) else m[1]
    return re.sub(r"(<<-?\s*['\"]?(\w+)['\"]?[^\n]*)\n.*?\n\s*\2\b", corpo, comando, flags=re.S)


def _larga(comando: str) -> bool:
    comando = _senza_testo_incluso(comando)
    return any(_LARGHE.search(p) and not _UN_FILE_DI_CODICE.search(p) for p in re.split(r"&&|\|\||;|\n", comando)
               if _LARGHE.search(p.split("|")[0]))


def _documento_vecchio(testo: str) -> bool:
    """Un documento dei programmi 5, 6 e 7 che non è un file di regole dalla prova 309 in poi. Il 29 dicembre 2026 lo scout aveva aperto le regole
    della 305, che riportano i numeri delle prove parenti: le regole vecchie sono piene di risultati."""
    if re.search(r"programma[567]/[\w./-]*[*?\[{]", testo):
        return True
    for nome in re.findall(r"[\w*?\[\]{}-]+\.md\b", testo):
        if re.search(r"[*?\[{]", nome):
            return True
        if nome in _PULITI:
            continue
        for cartella in _DOCUMENTI:
            f = RADICE / cartella / nome
            if f.is_file():
                n = re.match(r"# Prova (\d+)", f.read_text(encoding="utf-8", errors="replace"))
                if not n or int(n[1]) < PRIMA_PULITA:
                    return True
                # una prova già calcolata ha l'esito in fondo alle regole (31 dicembre 2026: lo scout ne aveva letti due senza volerlo)
                if (f.parent / f"RISULTATI_{f.name}").exists() or (f.parent / f"risultati_{f.stem.lower()}").exists():
                    return True
    return False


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
    if larga or any(re.search(p, t) for p in _VIETATI for t in testi) or any(_documento_vecchio(t) for t in testi):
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
