#!/usr/bin/env python3
"""Il blocco delle aree: ogni sessione scrive solo nella sua area e nei file in comune (richiesta del proprietario dell'11 novembre
2026: «una cartella con crypto dove ci scrivi solo tu, una cartella con stock dove ci scrive l'altra sessione e altre cartelle che
magari creo dopo tipo Forex»; la mappa e' in `AREE.json`, spiegata in `AREE.md`).

Gira come hook PreToolUse su Edit, Write, NotebookEdit e Bash. La sessione si riconosce dall'identificativo remoto
(`CLAUDE_CODE_REMOTE_SESSION_ID`, senza il prefisso prima del primo «_»), che vale anche per i suoi subagent. Leggere e' sempre
permesso: si blocca solo lo scrivere fuori dall'area.

* Edit, Write, NotebookEdit: il file deve stare nell'area della sessione o fra i file in comune; i file fuori dal repository
  (scratchpad, /tmp, ~/.claude) sono sempre permessi.
* Bash (riscritto il 31 dicembre 2026, `_comandi`): un controllo di buon senso sui comandi che scrivono (redirezioni `>`/`>>`, `tee`, `rm`, `mv`, `cp` verso, `touch`, `mkdir`,
  `sed -i`, `git add/rm/mv/checkout/clean`, `git restore` con una sorgente) con un percorso di un'altra area. `git restore` senza
  sorgente e' permesso anche su file di altre aree: scarta solo le modifiche locali (13 dicembre 2026). Non vede tutto (per esempio uno script Python
  che scrive): e' una protezione contro gli errori, non contro chi vuole aggirarla.
* Le regole comuni (`protetti` in `AREE.json`: `REGOLE_COMUNI.md`, `AREE.md`, `CLAUDE.md`, `.claude/`) le scrive solo la sessione
  dell'area `custode` (decisione del proprietario dell'11 dicembre 2026).
* Una sessione non registrata scrive solo nei file in comune finche' non si registra:
  `python3 .claude/hooks/aree.py registra <area>`.
* Fuori da una sessione remota (nessun identificativo, per esempio in locale o nei test) non blocca niente.

Qualunque errore nel leggere l'ingresso o la mappa: esce zitto senza bloccare, come gli altri hook del repo; i test
(`tests/test_hook_aree.py`) controllano i casi veri.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
MAPPA = RADICE / "AREE.json"


def carica(percorso: Path = MAPPA) -> dict:
    return json.loads(percorso.read_text(encoding="utf-8"))


def id_sessione() -> str:
    v = os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID", "").strip()
    return v.split("_", 1)[1] if "_" in v else v


def relativo(percorso: str, cwd: str = "") -> str | None:
    """Il percorso relativo alla radice del repository, o None se e' fuori dal repository."""
    p = Path(percorso)
    if not p.is_absolute():
        p = Path(cwd or os.getcwd()) / p
    try:
        return Path(os.path.normpath(p)).relative_to(RADICE).as_posix()
    except ValueError:
        return None


def _dentro(rel: str, prefisso: str) -> bool:
    prefisso = prefisso.rstrip("/")
    return rel == prefisso or rel.startswith(prefisso + "/")


def proprietario(rel: str, mappa: dict) -> str:
    """L'area di un percorso relativo: prima le aree con cartelle esplicite (la piu' lunga vince), poi i file in comune, poi l'area
    con la cartella «*»."""
    migliore, lung = None, -1
    for nome, a in mappa["aree"].items():
        for c in a.get("cartelle", []):
            if c != "*" and _dentro(rel, c) and len(c) > lung:
                migliore, lung = nome, len(c)
    if migliore:
        return migliore
    if any(_dentro(rel, c) for c in mappa.get("comuni", [])):
        return "comune"
    for nome, a in mappa["aree"].items():
        if "*" in a.get("cartelle", []):
            return nome
    return "comune"


def protetto(rel: str, mappa: dict) -> bool:
    """Le regole comuni (decisione del proprietario dell'11 dicembre 2026, `REGOLE_COMUNI.md`): le scrive solo la sessione custode."""
    return any(_dentro(rel, c) for c in mappa.get("protetti", []))


def permesso(rel: str | None, area: str | None, mappa: dict) -> bool:
    if rel is None or rel == "" or rel.startswith(".git/"):
        return True
    if protetto(rel, mappa):
        return area is not None and area == mappa.get("custode")
    chi = proprietario(rel, mappa)
    return chi == "comune" or (area is not None and chi == area)


# --- Bash: i percorsi che un comando scrive ---------------------------------------------------------------------------------------

_SCRIVE_TUTTI = {"rm", "rmdir", "touch", "mkdir", "truncate", "mv", "tee", "unlink", "shred"}
_SCRIVE_ULTIMO = {"cp", "install", "rsync", "ln"}
_GIT_SCRIVE = {"add", "rm", "mv", "checkout", "restore", "clean"}
_PAROLE = {"do", "then", "else", "elif", "if", "while", "until", "!", "{", "}", "done", "fi", "time", "exec"}   # parole della shell davanti a un comando
_PREFISSI = {"sudo", "timeout", "nice", "command", "env", "nohup"}
_AMBIENTE = ("HOME", "TMPDIR", "PWD")
IGNOTO = "\0"                                                            # segna un pezzo di percorso che si conosce solo quando il comando gira


def _argomenti(tok: list[str]) -> list[str]:
    return [t for t in tok if not t.startswith("-")]


_HEREDOC = re.compile(r"<<-?\s*['\"]?(\w+)['\"]?[^\n]*\n.*?\n\s*\1[ \t]*(?=\n|\)|$)", re.S)


_LIBERI = re.compile(r'\\?[^"\\$]*')                                        # dentro le virgolette doppie, fino a qualcosa di speciale
_SEMPLICI = re.compile(r"[\w./,:=@%+~^*?\[\]{}!-]*")


def _senza_heredoc(cmd: str) -> str:
    return _HEREDOC.sub(lambda m: m.group(0).split("\n", 1)[0], cmd)       # resta solo la riga col comando


def _chiusa(cmd: str, i: int) -> int:
    """La posizione della parentesi che chiude quella aperta prima di `i`, contando quelle dentro."""
    prof = 1
    while i < len(cmd):
        prof += {"(": 1, ")": -1}.get(cmd[i], 0)
        if not prof:
            return i
        i += 1
    return len(cmd)


def _comandi(cmd: str, var: dict[str, list[str]] | None = None) -> list[tuple[str, list[str], list[str]]]:
    """I comandi semplici di una riga di shell, in ordine: (tipo, parole, file delle redirezioni). Tipo «cmd», oppure «(» e «)» per un gruppo a parte.

    Riscritto il 31 dicembre 2026 (il proprietario: «Sì correggi», dopo due prove delle azioni ferme per errore). Prima il comando si spezzava anche dentro le virgolette, quindi una parola di un programma
    (`ln or x`) passava per un comando con un file; un file fra virgolette, una variabile o una cartella scelta con `cd` si leggevano male. Ora: il testo fra virgolette resta una parola sola; i commenti si
    saltano; una variabile assegnata nello stesso comando (anche con `for`) si sostituisce; quello che si conosce solo a comando avviato si segna `IGNOTO`. I comandi dentro `$( )`, `bash -c` ed `eval` si leggono."""
    var = {} if var is None else var
    out: list[tuple[str, list[str], list[str]]] = []
    parole: list[list[str]] = []                                          # ogni parola con tutti i suoi valori possibili
    redir: list[list[str]] = []
    pezzo: list[str] | None = None                                        # la parola in corso, un valore per ogni strada di `for`
    verso_file = False
    n, i = len(cmd), 0

    def attacca(valori: list[str]) -> None:
        nonlocal pezzo
        pezzo = [a + b for a in (pezzo or [""]) for b in valori][:200]

    def chiudi_parola() -> None:
        nonlocal pezzo, verso_file
        if pezzo is not None:
            (redir if verso_file else parole).append(pezzo)
            pezzo, verso_file = None, False

    def chiudi() -> None:
        nonlocal parole, redir
        chiudi_parola()
        while parole and parole[0][0] in _PAROLE:
            parole = parole[1:]
        if parole and parole[0][0] == "for" and len(parole) > 2 and parole[2][0] == "in":
            var[parole[1][0]] = [v for p in parole[3:] for v in p] or [IGNOTO]
        elif parole and all(re.match(r"[A-Za-z_]\w*=", p[0]) for p in parole):
            for p in parole:                                              # A=x B=y: assegnazioni per i comandi dopo
                var[p[0].split("=", 1)[0]] = [v.split("=", 1)[1] for v in p]
        elif parole or redir:
            out.append(("cmd", [v for p in parole for v in p], [v for r in redir for v in r]))
        parole, redir = [], []

    def variabile(i: int, dentro: bool) -> int:
        """Legge `$X`, `${X}`, `$(...)`, `$((...))` da `i` (che punta al dollaro) e torna la posizione dopo."""
        nonlocal pezzo
        if cmd.startswith("$((", i):
            attacca([IGNOTO])
            return _chiusa(cmd, i + 2) + 1
        if cmd.startswith("$(", i):
            fine = _chiusa(cmd, i + 2)
            interno = cmd[i + 2:fine]
            out.extend(_comandi(interno, dict(var)))
            attacca(["/tmp/mktemp"] if re.match(r"\s*mktemp\b(?!.*(\s-p|--tmpdir=))", interno) else [IGNOTO])
            return fine + 1
        m = re.match(r"\$\{(\w+)\}|\$(\w+)|\$\{[^}]*\}|\$[@*#?$!-]", cmd[i:])
        if not m:
            attacca(["$"])
            return i + 1
        nome = m[1] or m[2]
        valori = var.get(nome) or ([os.environ[nome]] if nome in _AMBIENTE and os.environ.get(nome) else [IGNOTO])
        if not dentro and any(" " in v or "\n" in v for v in valori):      # senza virgolette la shell separa le parole
            pezzi = [w for v in valori for w in v.split()]
            if pezzo is None and (i + len(m[0]) >= n or cmd[i + len(m[0])] in " \t\n;|&)"):
                for w in pezzi:
                    pezzo = [w]
                    chiudi_parola()
                return i + len(m[0])
            valori = pezzi
        attacca(valori)
        return i + len(m[0])

    while i < n:
        c = cmd[i]
        if c == "\\" and i + 1 < n:
            if cmd[i + 1] != "\n":
                attacca([cmd[i + 1]])
            i += 2
        elif c == "'":
            fine = cmd.find("'", i + 1)
            fine = n if fine < 0 else fine
            attacca([cmd[i + 1:fine]])
            i = fine + 1
        elif c == '"':
            attacca([""])
            i += 1
            while i < n and cmd[i] != '"':
                if cmd[i] == "\\" and i + 1 < n and cmd[i + 1] in '"\\$`\n':
                    attacca([cmd[i + 1]])
                    i += 2
                elif cmd[i] == "$":
                    i = variabile(i, True)
                else:
                    fine = _LIBERI.match(cmd, i).end()
                    attacca([cmd[i:fine]])
                    i = fine
            i += 1
        elif c == "$":
            i = variabile(i, False)
        elif c == "`":
            fine = cmd.find("`", i + 1)
            fine = n if fine < 0 else fine
            out.extend(_comandi(cmd[i + 1:fine], dict(var)))
            attacca([IGNOTO])
            i = fine + 1
        elif c == "#" and pezzo is None:
            fine = cmd.find("\n", i)
            i = n if fine < 0 else fine
        elif cmd.startswith("[[", i) and pezzo is None:                    # un confronto: qui «>» non scrive niente
            fine = cmd.find("]]", i)
            i = n if fine < 0 else fine + 2
        elif c in "<>" or (c == "&" and cmd.startswith("&>", i)):
            if c == ">" and not (pezzo and re.fullmatch(r"\d+", pezzo[0])):
                chiudi_parola()
                i += 2 if cmd.startswith((">>", ">|"), i) else 1
                if i < n and cmd[i] == "&":                                # >&2
                    i += 1
                    while i < n and (cmd[i].isdigit() or cmd[i] == "-"):
                        i += 1
                else:
                    verso_file = True
            else:                                                          # <, <<, 2>, 2>&1, &>: non si guardano, e il loro file non è un argomento
                if pezzo and re.fullmatch(r"\d+", pezzo[0]):
                    pezzo = None
                chiudi_parola()
                i = re.compile(r"&?[<>]+[&|-]?\s*(?:'[^']*'|\"[^\"]*\"|[^\s;&|<>()]*)").match(cmd, i).end()
        elif c in ";|&\n":
            chiudi()
            i += 1
        elif c in "()" and (pezzo is None or c == ")"):
            chiudi()
            out.append((c, [], []))
            i += 1
        elif c.isspace():
            chiudi_parola()
            i += 1
        else:
            fine = max(i + 1, _SEMPLICI.match(cmd, i).end())
            attacca([cmd[i:fine]])
            i = fine
    chiudi()
    return [y for x in out for y in ([x] if x[0] != "cmd" else _dentro_la_shell(x, var))]


def _spoglia(tok: list[str]) -> list[str]:
    """Senza assegnazioni e senza i comandi che ne lanciano un altro (`sudo`, `timeout 60`, `env A=1`)."""
    while tok and (re.fullmatch(r"[A-Za-z_]\w*=.*", tok[0], re.S) or tok[0] in _PREFISSI):
        if tok[0] == "timeout":
            resto = tok[1:]
            while resto and resto[0].startswith("-"):
                resto = resto[1:]
            tok = resto[1:]
        else:
            tok = tok[1:]
    return tok


def _dentro_la_shell(x: tuple[str, list[str], list[str]], var: dict[str, list[str]]) -> list[tuple[str, list[str], list[str]]]:
    """`bash -c "..."` ed `eval "..."`: il testo è un altro comando e si legge come tale."""
    tok = _spoglia(x[1])
    if tok and Path(tok[0]).name in ("bash", "sh", "zsh") and "-c" in tok[1:-1] or tok and tok[0] in ("bash", "sh", "zsh") and len(tok) > 2 and re.fullmatch(r"-\w*c", tok[1]):
        k = next(k for k, t in enumerate(tok) if re.fullmatch(r"-\w*c", t))
        return [x, ("(", [], []), *_comandi(_senza_heredoc(tok[k + 1])), (")", [], [])]
    if tok and tok[0] == "eval":
        return [x, *_comandi(_senza_heredoc(" ".join(tok[1:])), dict(var))]
    return [x]


def _restore_con_sorgente(argomenti: list[str]) -> bool:
    """`git restore` con una sorgente scelta (`--source`, `-s`, anche unito ad altre lettere come `-Ws`) può scrivere un contenuto
    diverso dalla versione salvata; senza sorgente riporta il file a quella salvata e basta (richiesta del proprietario del 13 dicembre
    2026: la sessione delle azioni non poteva scartare tre file di `audits/` cambiati per sbaglio da un suo agente)."""
    for a in argomenti:
        if a == "--":
            break
        if a.startswith("--source") or (a.startswith("-") and not a.startswith("--") and "s" in a[1:]):
            return True
    return False


def scritti_da_bash(cmd: str, cwd: str = "") -> list[str]:
    """I percorsi che il comando scrive (stima), completi quando si può: redirezioni e argomenti dei comandi che scrivono, partendo dalla cartella scelta con `cd`. Un percorso che si conosce solo a comando
    avviato contiene `IGNOTO`."""
    fuori: list[str] = []
    base = cwd or str(RADICE)
    pila: list[str] = []

    def aggiungi(percorsi: list[str]) -> None:
        for p in percorsi:
            if p:
                fuori.append(p if p.startswith(("/", IGNOTO)) else f"{base}/{p}")

    for tipo, tok, redir in _comandi(_senza_heredoc(cmd)):
        if tipo == "(":
            pila.append(base)
            continue
        if tipo == ")":
            base = pila.pop() if pila else base
            continue
        aggiungi(redir)
        tok = _spoglia(tok)
        if not tok:
            continue
        verbo, resto = Path(tok[0]).name, tok[1:]
        if verbo in ("cd", "pushd"):
            dove = next(iter(_argomenti(resto)), "") or os.environ.get("HOME", IGNOTO)
            dove = os.environ.get("HOME", IGNOTO) + dove[1:] if dove.startswith("~") else dove
            base = dove if dove.startswith(("/", IGNOTO)) else os.path.normpath(f"{base}/{dove}")
        elif verbo in _SCRIVE_TUTTI:
            aggiungi(_argomenti(resto))
        elif verbo in _SCRIVE_ULTIMO:
            aggiungi(_argomenti(resto)[-1:])
        elif verbo == "sed" and any(t.startswith("-i") or t.startswith("--in-place") for t in resto):
            copioni = {k + 1 for k, t in enumerate(resto) if t in ("-e", "-f")}
            altri = _argomenti([t for k, t in enumerate(resto) if k not in copioni])
            aggiungi(altri if copioni else altri[1:])
        elif verbo == "git" and resto:
            sotto, dopo = _sotto_git(tok)
            if sotto == "restore" and not _restore_con_sorgente(dopo):
                continue                    # scarta solo le modifiche locali: torna alla versione salvata, nessun contenuto nuovo
            if sotto in _GIT_SCRIVE:
                aggiungi([t for t in _argomenti(dopo) if t not in (".", "HEAD")])
    return fuori


# --- la storia chiusa di un'area ripartita da zero (decisione del proprietario dell'11 dicembre 2026) ---------------------------------

_GIT_STORIA = {"log", "show", "blame", "annotate", "cat-file", "rev-list", "archive", "reflog", "whatchanged", "format-patch",
               "shortlog", "grep", "bisect", "worktree", "clone", "bundle", "fsck", "verify-pack", "unpack-objects", "show-branch",
               "name-rev", "describe", "notes", "replay", "cherry", "range-diff", "difftool"}
_GIT_OPZIONI_CON_VALORE = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path", "--config-env"}
_REVISIONE = re.compile(r"(\.\.|~|\^|@\{|^HEAD|^ORIG_HEAD|^FETCH_HEAD|^origin/|^[0-9a-f]{7,40}$|:)")
_WEB_STORIA = re.compile(r"(?i)(raw\.githubusercontent\.com|codeload\.github\.com|github\.com/[^/\s]+/[^/\s]+/(commits?|blob|tree|compare|"
                         r"raw|archive|blame|tarball|zipball)|api\.github\.com/repos/[^\s]*/(commits|git/|compare|contents|"
                         r"tarball|zipball|branches/[^/\s]+/protection)|repos/[^\s]*/(commits|git/|compare|contents|tarball|zipball))")


def _sotto_git(tok: list[str]) -> tuple[str, list[str]]:
    """Il sottocomando di git e i suoi argomenti, saltando le opzioni globali (`git -C x --no-pager log` -> log)."""
    i = 1
    while i < len(tok):
        t = tok[i]
        if t in _GIT_OPZIONI_CON_VALORE:
            i += 2
            continue
        if t.startswith("-"):
            i += 1
            continue
        return t, tok[i + 1:]
    return "", []


def motivo_storia(strumento: str, ingresso: dict, area: str | None, mappa: dict) -> str:
    """Una sessione di un'area «ripartita da zero» non apre la storia di git (i salvataggi di prima) né le pagine di GitHub che la
    mostrano: il lavoro vecchio non deve tornare per sbaglio (il proprietario, 11 dicembre 2026: «i file vecchi non voglio che rimangano
    visibili altrimenti il rischio è che la nuova sessione faccia gli stessi errori della vecchia»). Lo stato di oggi si legge."""
    data = (mappa.get("aree", {}).get(area or "", {}) or {}).get("storia_chiusa_prima_del")
    if not data:
        return ""
    msg = (f"l'area «{area}» e' ripartita da zero il {data}: la storia di prima (salvataggi vecchi di git, pagine della storia su "
           f"GitHub) non si apre (decisione del proprietario dell'11 dicembre 2026, REGOLE_COMUNI.md). Si lavora sui file di oggi")
    if strumento == "WebFetch":
        return msg if _WEB_STORIA.search(str(ingresso.get("url") or "")) else ""
    if strumento != "Bash":
        return ""
    for _, tok, _ in _comandi(_senza_heredoc(str(ingresso.get("command") or ""))):
        tok = _spoglia(tok)
        if not tok:
            continue
        verbo = Path(tok[0]).name
        if verbo == "git":
            sotto, resto = _sotto_git(tok)
            if sotto in _GIT_STORIA:
                return msg
            if sotto == "fetch" and any(a.startswith(("--unshallow", "--deepen", "--depth", "--shallow")) for a in resto):
                return msg
            if sotto in ("diff", "checkout", "restore", "switch", "reset", "stash", "merge-base", "ls-tree", "read-tree"):
                prima = resto[: resto.index("--")] if "--" in resto else resto
                if any(a.startswith("--source") for a in resto) or any(_REVISIONE.search(a) for a in prima
                                                                        if not a.startswith("-")) or sotto in ("ls-tree", "read-tree"):
                    return msg
        elif verbo in ("gh", "curl", "wget") and _WEB_STORIA.search(" ".join(tok)):
            return msg
    return ""


def _prima_dell_ignoto(c: str, area: str | None, mappa: dict) -> str | None:
    """Un percorso con un pezzo che si conosce solo a comando avviato. None = la parte certa dice di chi è: vale la regola di sempre; "" = va bene; altrimenti il motivo. Chi non ha tutto il resto del
    repository deve scrivere il percorso per esteso: non è il file di un altro, è un percorso che non si vede."""
    cartella = c.split(IGNOTO, 1)[0].rpartition("/")[0]
    if cartella and ".." not in c.split(IGNOTO, 1)[1]:
        rel = relativo(cartella)
        if rel is None and not str(RADICE).startswith(cartella + "/"):
            return ""                                                        # tutto fuori dal repository
        if rel and rel != "." and any(_dentro(rel, p) for a in mappa["aree"].values() for p in a.get("cartelle", []) if p != "*"):
            return None                                                      # dentro la cartella di un'area: si sa di chi è
        if rel and rel != "." and not any(_dentro(p.rstrip("/"), rel) for a in mappa["aree"].values() for p in a.get("cartelle", []) if p != "*"):
            return None                                                      # in una cartella che non ne contiene altre
    if area and "*" in mappa["aree"].get(area, {}).get("cartelle", []):
        return ""                                                            # l'area che ha tutto il resto: come prima
    return ("il percorso da scrivere si conosce solo quando il comando gira (una variabile o un comando fra parentesi): non si vede in quale cartella finisce. Non e' un divieto: rifallo pure, con il percorso "
            "scritto per esteso nel comando (o la variabile assegnata nello stesso comando), nella cartella della tua area")


def motivo(strumento: str, ingresso: dict, area: str | None, mappa: dict, cwd: str = "") -> str:
    storia = motivo_storia(strumento, ingresso, area, mappa)
    if storia:
        return storia
    if strumento in ("Edit", "Write", "NotebookEdit"):
        candidati = [str(ingresso.get("file_path") or ingresso.get("notebook_path") or "")]
    elif strumento == "Bash":
        candidati = scritti_da_bash(str(ingresso.get("command") or ""), cwd)
    else:
        return ""
    for c in candidati:
        if not c:
            continue
        if IGNOTO in c and (ignoto := _prima_dell_ignoto(c, area, mappa)) is not None:
            if ignoto:
                return ignoto
            continue
        rel = relativo(c, cwd)
        if not permesso(rel, area, mappa):
            if protetto(rel, mappa):
                return (f"«{rel}» e' una regola comune: la cambia solo la sessione custode («{mappa.get('custode')}»), e solo su richiesta "
                        f"esplicita del proprietario (REGOLE_COMUNI.md, decisione dell'11 dicembre 2026). Una proposta si scrive nella "
                        f"propria area e si porta al proprietario")
            chi = proprietario(rel, mappa)
            if area is None:
                return (f"questa sessione non ha un'area registrata: puo' scrivere solo nei file in comune. «{rel}» e' dell'area «{chi}». "
                        f"Registrala con: python3 .claude/hooks/aree.py registra <area> (le aree sono in AREE.json, spiegate in AREE.md)")
            return (f"«{rel}» e' dell'area «{chi}»: questa sessione e' dell'area «{area}» e scrive solo nella sua area e nei file in comune "
                    f"(AREE.md; regola del proprietario dell'11 novembre 2026)")
    return ""


def main() -> int:
    try:
        dati = json.load(sys.stdin)
        sid = id_sessione()
        if not sid:
            return 0
        mappa = carica()
        area = mappa.get("sessioni", {}).get(sid)
        m = motivo(str(dati.get("tool_name") or ""), dict(dati.get("tool_input") or {}), area, mappa, str(dati.get("cwd") or ""))
    except Exception:  # noqa: BLE001
        return 0
    if m:
        print(f"[aree] bloccato: {m}", file=sys.stderr)
        return 2
    return 0


def registra(area: str) -> int:
    mappa = carica()
    if area not in mappa["aree"]:
        print(f"area sconosciuta: {area}; le aree sono {sorted(mappa['aree'])} (AREE.json)")
        return 1
    sid = id_sessione()
    if not sid:
        print("nessun identificativo di sessione remota: niente da registrare")
        return 1
    mappa.setdefault("sessioni", {})[sid] = area
    MAPPA.write_text(json.dumps(mappa, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"sessione {sid} registrata nell'area «{area}»: ricorda di committare AREE.json")
    return 0


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "registra":
        sys.exit(registra(sys.argv[2]))
    sys.exit(main())
