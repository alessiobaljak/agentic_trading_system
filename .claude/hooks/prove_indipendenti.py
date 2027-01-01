#!/usr/bin/env python3
"""La regola di pietra nel codice (il proprietario, 29 dicembre 2026: «le nuove strategie non possono assolutamente vedere gli anni ed i risultati delle
altre strategie»; `research/VAULT.md`). Hook PreToolUse su Bash, Read, Grep, Glob, Write e Edit. Vale per due ruoli, riconosciuti da `agent_type`:

* **chi scrive le idee** (strategy-scout, -azioni, -forex): nessun risultato di nessuno;
* **chi calcola** (strategy-researcher, -azioni, -forex; dal 1° gennaio 2027, «Fai tutte e 5»): solo la sua prova. La prova è quella del primo file di regole che apre: si ricorda per `agent_id`, e da lì in poi si aprono solo i file che ne portano il nome. Il codice `.py` degli altri si legge.

La sessione principale e gli altri agenti non sono toccati. È una rete, non un muro: un programma già lanciato legge quello che vuole. Un ingresso illeggibile non blocca niente (come gli altri hook)."""
from __future__ import annotations

import json
import re
import sys
import tempfile
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
CHI = {"strategy-scout", "strategy-scout-azioni", "strategy-scout-forex"}      # uno per settore dal 31 dicembre 2026; il forex dal 1° gennaio 2027
CALCOLA = {"strategy-researcher", "strategy-researcher-azioni", "strategy-researcher-forex"}
MEMORIA = Path(tempfile.gettempdir()) / "prova_di_chi_calcola"      # un file per agente: la sua prova
PRIMA_PULITA = 309      # le regole scritte dalla 309 in poi non citano risultati (tests/test_prove_indipendenti.py); quelle di prima sì
_DOCUMENTI = ("research/programma5", "research/programma6", "research/programma7")
_PULITI = {"METODO_PROVE.md", "CHI_CALCOLA.md", "MODELLO_REGOLE.md", "TRECENTONOVESIMA.md", "TRECENTODECIMA.md"}      # il metodo senza risultati e i due esempi di regole
_VIETATI = [
    r"RISULTATI_", r"risultati_", r"vault_", r"VAULT_", r"aperture\.json", r"decisioni_del_proprietario", r"\baudits\b", r"\bgate2\b", r"\ballocazione\b", r"research/trials", r"REGISTRO\.md", r"research/INDEX",
    r"--(prova|riepilogo|cerca)\b", r"storico_mesi", r"MISURA", r"andremo_live", r"leve_di_profitto", r"state\.md", r"SESSION_STATE", r"CONFRONTO", r"ops/results",
    r"scout/idee_", r"idee/LOG", r"programma5/(STATO|avanti|idee)", r"MIGLIORARE_", r"misure_(f5|g1)", r"paper/PAPER", r"paper\.json",
    # le azioni (il proprietario, 29 dicembre 2026: «valga anche per la sessione delle stock»)
    r"ELENCO_PROVE", r"stock/revisioni", r"stock/STATO", r"stock/backlog", r"stock/(paper|demo\w*)/", r"PROPOSTE_SCOUT", r"CHIUSO_TUTTE", r"CONTROLLO_ESAME", r"PROPOSTA_ANNI",
    # buchi segnalati dalla sessione delle azioni il 29 dicembre 2026 (stock/backlog.md), chiusi il 31
    r"PROGRAMMA_OGNI_GIORNO", r"METODO_REVISIONE", r"da_fare_proprietario", r"domande_intermediari", r"stock/(insieme|miglioramenti)\b", r"forex/(insieme|miglioramenti|revisioni|paper|servizio|STATO|backlog)", r"components/(stock|forex)", r"domande/\w+\.json", r"research/insieme",
    r"prova_\d+/(?!REGOLE\.md|[\w/]*\.py\b)",
    # revisione degli agenti del 1° gennaio 2027: il registro senza opzioni stampava i verdetti, e questi documenti dicono che cosa gira e com'è andata
    r"research\.src\.registro(?!\s+--doppioni)\b(?=\s*($|[|;&>-]))", r"docs/(backlog|capito|conto_vero|parita_aree)", r"PROPOSTA_CLAUDE_MD", r"test_(strategie_restano_accese|anni_in_perdita)", r"scripts/parita_aree",
    r"agents/(strategy-(improver|combiner)|portfolio-allocator|gate2-reconciler)", r"lib/(strategie|dettagli)", r"research/miglioramenti", r"bot/portafoglio", r"ASTICELLA", r"programma6/asticella\.py",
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


# ---- chi calcola: solo la sua prova ----
# quello che non dice niente di altre prove: i suoi file temporanei, il codice, i minimi veri di Binance, il file delle aperture (serve a sapere se la propria è aperta), i nomi dei test
_LECITI = re.compile(r"(?<![\w$])/tmp/[\w./*-]*|\$\{?\w+\}?/[\w./*-]*|[\w./*{},-]*\.pyc?\b|[\w./-]*filtri_binance_[\w-]+\.json|[\w./-]*aperture\.json")
_REGOLE_CRYPTO = re.compile(r"programma[567]/(?!RISULTATI_|VAULT_)([A-Z][A-Z_0-9]{5,})\.md")
_REGOLE_ALTRE = re.compile(r"(stock|forex)/ricerca/prova_0*(\d+)\b")
_SOLO_CODICE = re.compile(r"--include[= ]['\"]?\*\.py|-name\s+['\"]?[\w*]*\.py|(--type[= ]|-t\s*)py\b|-g\s+['\"]?\*\.py|\s(research/src|bot|scripts|tests)/?(\s|$)")


def _sua_prova(agente: str, testi: list) -> str:
    """Il nome della prova di questo agente («trecentoquarantottesima» o «stock/12»), "" se non si sa ancora. Lo fissa il primo file di regole che nomina."""
    f = MEMORIA / re.sub(r"\W", "", agente)
    if f.is_file():
        return f.read_text(encoding="utf-8")
    for t in testi:
        for m in re.finditer(f"{_REGOLE_CRYPTO.pattern}|{_REGOLE_ALTRE.pattern}", t):
            nome = m[1].lower() if m[1] else f"{m[2]}/{m[3]}"
            if m[1] and f"{m[1]}.md" in _PULITI | {"METODO.md"}:
                continue
            if m[1]:                                       # i file della revisione portano il numero, non il nome
                regole = next(iter(sorted(RADICE.glob(f"research/programma[567]/{m[1]}.md"))), None)
                n = re.match(r"# Prova (\d+)", regole.read_text(encoding="utf-8", errors="replace")) if regole else None
                nome += f" {n[1]}" if n else ""
            if agente:
                MEMORIA.mkdir(exist_ok=True)
                f.write_text(nome, encoding="utf-8")
            return nome
    return ""


def _senza_i_suoi(testo: str, sua: str) -> str:
    """Il testo senza i nomi che può usare: codice, file leciti e tutto quello che porta il nome della sua prova."""
    testo = _LECITI.sub(" ", testo)
    if "/" in sua:
        area, n = sua.split("/")
        return re.sub(rf"[\w./-]*{area}/ricerca/(dati/)?(prova_|p)0*{n}\b[\w./*{{}},-]*", " ", testo)
    nome, _, n = sua.partition(" ")
    testo = re.sub(rf"[\w./*-]*(?<![a-z]){nome}(?![a-z])[\w./*{{}},-]*", " ", testo, flags=re.I) if nome else testo
    return re.sub(rf"[\w./*-]*(prova_?|trials/\*?){n}(?!\d)[\w./*{{}},-]*", " ", testo, flags=re.I) if n else testo


def _senza_elenchi(comando: str) -> str:
    """Il comando senza i pezzi che danno solo nomi e grandezze di file (ls, du, wc -l): i nomi non dicono gli esiti."""
    return "\n".join(p for p in re.split(r"&&|\|\||;|\n", comando) if not re.match(r"\s*(ls|du|stat|wc)\b[^|]*(\||$)", p))


def _larga_per_chi_calcola(comando: str, sua: str) -> bool:
    for p in re.split(r"&&|\|\||;|\n", _senza_testo_incluso(comando)):
        testa = re.split(r"(?<!\\)\|(?=\s)", p)[0]          # il primo comando della fila; «\\|» dentro una ricerca non è una fila
        if not _LARGHE.search(testa) or _SOLO_CODICE.search(testa) or (re.search(r"\bgrep\b", testa) and not re.search(r"git\s+grep|\s-\w*[rR]|--recursive", testa)):
            continue
        if re.search(r"\bgit\s+(log|show)\b", testa) and re.search(r"(format|pretty)[= ]", testa) and not re.search(r"%[sbBN]|oneline|short|medium|full", testa):
            continue                                       # solo impronte e ore: i titoli dei salvataggi dicono gli esiti
        if re.search(r"\bgrep\b", testa) and re.search(r"[\w*]\.py\b", re.sub(r"'[^']*'(?=\s+[\w.-])|\"[^\"]*\"(?=\s+[\w.-])", " ", testa, count=1)):
            continue                                       # cerca solo dentro file di codice
        if _senza_i_suoi(testa, sua) != _LECITI.sub(" ", testa) and not re.search(r"\bgit\s+log\b", testa):
            continue                                       # una ricerca nella sua cartella
        return True
    return False


def motivo_di_chi_calcola(dati: dict) -> str:
    strumento, x = str(dati.get("tool_name") or ""), dict(dati.get("tool_input") or {})
    if strumento == "Bash":
        testi = [str(x.get("command") or "")]
    elif strumento in ("Read", "Grep", "Glob"):
        testi = [str(x.get(k) or "") for k in ("file_path", "path", "glob")] + ([str(x.get("pattern") or "")] if strumento == "Glob" else [])
    else:
        return ""
    sua = _sua_prova(str(dati.get("agent_id") or ""), testi)
    larga = _larga_per_chi_calcola(testi[0], sua) if strumento == "Bash" else (strumento == "Grep" and not re.search(r"\.(py|json|md|html|txt|csv)$", testi[1]) and "py" not in (testi[2] + str(x.get("type") or ""))
                                                                              and _senza_i_suoi(testi[1], sua) == testi[1] and not re.search(r"research/src|/bot\b|/tests\b|/scripts\b", testi[1]))
    resto = [_senza_i_suoi(_senza_elenchi(t) if strumento == "Bash" else t, sua) for t in testi]
    if larga or any(re.search(p, t) for p in _VIETATI for t in resto) or any(_documento_vecchio(t) for t in resto):
        return (f"chi calcola vede solo la sua prova{f' ({sua})' if sua else ''} e mai i risultati delle altre (regola di pietra, research/VAULT.md). Il codice si legge e si cerca con --include=*.py; il registro si chiede solo con --doppioni; il salvataggio con `git log -1 --format=%h` (i titoli dicono gli esiti). "
                "Se ti serviva per la tua prova, scrivilo nel rapporto: non cercare un'altra strada")
    return ""


def _programma_che_sbircia(dati: dict) -> bool:
    """Chi scrive le idee non può aggirare il blocco scrivendo un programma che apre i risultati (1° gennaio 2027)."""
    x = dict(dati.get("tool_input") or {})
    nome, testo = str(x.get("file_path") or ""), str(x.get("content") or "") + str(x.get("new_string") or "")
    return bool(re.search(r"\.(py|sh|js|ipynb)$", nome)) and any(re.search(p, testo) for p in _VIETATI)


def motivo(dati: dict) -> str:
    chi = str(dati.get("agent_type") or "")
    if chi in CALCOLA:
        return motivo_di_chi_calcola(dati)
    if chi not in CHI:
        return ""
    if str(dati.get("tool_name") or "") in ("Write", "Edit") and _programma_che_sbircia(dati):
        return "chi scrive un'idea nuova non scrive programmi che aprono i risultati delle altre strategie (regola di pietra, research/VAULT.md): si contano solo i casi, dai dati di mercato"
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
