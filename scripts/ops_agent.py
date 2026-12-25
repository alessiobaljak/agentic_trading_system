"""IL PONTE — comandi chiesti via git, eseguiti sulla VPS, risposte rimesse su git.

IL PROBLEMA. Chi scrive il codice non ha accesso alla macchina, e ogni diagnosi
passa da un copia-incolla manuale: un giro di domanda-risposta costa minuti di
attenzione umana e si perde a ogni sessione. Serve un canale, ma su una macchina
che tiene chiavi Binance e gestisce posizioni un canale sbagliato e' peggio del
problema.

COME FUNZIONA. Un file di richiesta viene committato nel repo; questo agente lo
trova al giro successivo, esegue, e ricommitta la risposta. Nessuna porta aperta,
nessuna chiave su GitHub, nessun runner esterno con accesso alla shell.

LE TRE PROPRIETA' CHE LO RENDONO ACCETTABILE

1. LA LISTA BIANCA NON STA NEL REPO. Vive in `ops/allowlist`, sulla macchina, ed e'
   ignorata da git. E' la differenza fra "esegue solo cio' che il proprietario ha
   approvato" e "esegue cio' che chiede chi ha scritto la richiesta": se la lista
   fosse versionata, chiunque possa committare potrebbe ampliarla, e il controllo
   sarebbe finto.
2. NIENTE SHELL. Il comando viene da `shlex.split` ed eseguito senza shell, quindi
   `;`, backtick e pipe non hanno alcun potere. La richiesta puo' solo NOMINARE una
   voce della lista, mai comporre un comando.
3. ARGOMENTI RISTRETTI. Solo dove la voce lo consente esplicitamente (`+args`), e
   solo caratteri innocui. Un argomento che non passa la verifica ferma l'intera
   richiesta invece di essere ripulito in silenzio.

In piu': timeout su ogni esecuzione, output troncato, e una passata di oscuramento
su tutto cio' che somiglia a una chiave — perche' il risultato finisce in un repo,
e un segreto committato per sbaglio va considerato compromesso per sempre.
"""
from __future__ import annotations

import os
import re
import shlex
import stat
import subprocess
import time
from typing import Optional

APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQ_DIR = os.path.join(APP_DIR, "ops", "requests")
RES_DIR = os.path.join(APP_DIR, "ops", "results")
ALLOWLIST = os.path.join(APP_DIR, "ops", "allowlist")
# I CANALI PER AREA (regole comuni dell'11 dicembre 2026, punto 6). Le crypto restano dove sono
# (`ops/requests` -> `ops/results`, lista bianca `ops/allowlist`); ogni altra area ha la sua cassetta
# `ops/aree/<area>/requests` -> `ops/aree/<area>/results` e la SUA lista bianca (in OPS_ETC, qui sotto).
# Una richiesta di un'area puo' nominare solo le voci della
# lista della sua area: la cassetta delle azioni non puo' chiedere i comandi del bot delle crypto.
AREE_DIR = os.path.join(APP_DIR, "ops", "aree")
AREA_RE = re.compile(r"[a-z][a-z0-9_]{1,30}")       # si usa con fullmatch: niente a capo finale (revisione C336)
# Le liste bianche e gli utenti delle AREE stanno FUORI dal repository (revisione dell'11 dicembre 2026, C332 e C335): git non le
# puo' sovrascrivere e un file lasciato in ops/ non diventa la lista di nessuno. Per ogni area: `<OPS_ETC>/allowlist.<area>` (la lista)
# e `<OPS_ETC>/utente.<area>` (l'utente di sistema separato con cui girano i suoi comandi: senza, i comandi dell'area non girano, C331);
# facoltativo `<OPS_ETC>/env.<area>` (righe NOME=valore, l'unico ambiente oltre a PATH, HOME, LANG e TZ).
OPS_ETC = os.getenv("OPS_ETC", "/etc/trading-ops")
MAX_RICHIESTA = 4096                                  # byte letti al massimo da una richiesta (C330)

# argomenti ammessi: niente spazi, niente metacaratteri, niente percorsi risalenti.
ARG_RE = re.compile(r"^[A-Za-z0-9._:=/@+-]+$")
MAX_OUTPUT = int(os.getenv("OPS_MAX_OUTPUT", "20000"))
TIMEOUT_S = float(os.getenv("OPS_TIMEOUT_S", "900"))

# Cio' che non deve MAI finire in un file committato. Meglio oscurare qualche riga
# innocua che pubblicare una chiave: un segreto finito in un repo e' compromesso
# anche se il commit viene poi rimosso.
# I nomi che dicono «qui c'e' un segreto». `private_key` (e quindi `private_key_id`) dal
# 27 novembre 2026: sono i nomi del file di servizio di Firebase (audit del 26 novembre,
# problema salute-5). `segnale_di_vita` dal 25 dicembre 2026: l'indirizzo del servizio
# che avvisa se il bot si ferma e' un segreto (revisione del conto vero, C463).
_NOMI_SEGRETI = r"api[_-]?key|secret|token|password|passwd|credential|private[_-]?key|segnale_di_vita"
SECRET_RE = re.compile(
    r"(?i)("
    # NOME=valore e NOME: valore. La ricerca parte solo dall'inizio di una parola (il
    # `(?<!...)`) e legge la parola una volta sola (il `(?=...)` controlla che contenga
    # uno dei nomi): a parita' di nomi le parti oscurate sono le stesse di prima, ma una
    # riga lunga senza separatori non costa piu' un tempo che cresce col quadrato della
    # lunghezza (40.000 lettere di fila: 52 secondi prima, misurato il 27 novembre 2026).
    r"(?<![A-Za-z0-9_-])(?=[A-Za-z0-9_-]*?(?:" + _NOMI_SEGRETI + r"))"
    r"[A-Za-z0-9_-]+\s*[:=]\s*\S+"
    r"|sk-[A-Za-z0-9-]{16,}"
    # i token GitHub hanno prefissi diversi per tipo: ghp_ (classici), github_pat_
    # (fine-grained), piu' quelli di installazione e di refresh. Coprirne solo uno
    # lascia passare gli altri, ed e' il tipo di svista che si scopre quando il
    # token e' gia' uscito.
    r"|gh[pousr]_[A-Za-z0-9]{20,}"
    r"|github_pat_[A-Za-z0-9_]{20,}"
    r"|AIza[A-Za-z0-9_-]{20,}"
    # credenziali dentro un URL (https://utente:token@host): e' la forma in cui un
    # token compare in `git remote -v` e nei messaggi di errore di git, cioe'
    # proprio nell'output che questo agente rimanda indietro.
    r"|://[^\s/:@]+:[^\s/@]+@"
    r")")

# Le chiavi private (PEM, OpenSSH, PGP; RSA, EC, ED25519...): si toglie TUTTO il blocco,
# dalla riga BEGIN alla riga END, perche' il segreto e' il corpo. Fino al 27 novembre 2026
# si toglieva solo la riga BEGIN e il corpo restava (audit del 26 novembre, salute-5).
# Fra le due righe si toglie qualunque carattere: vale anche con gli a capo scritti come
# \n (un JSON, una riga NOME=valore) e con data e processo davanti a ogni riga
# (journalctl). Se la riga END manca (testo tagliato) si toglie cio' che puo' essere
# corpo: lettere, cifre, + / =, spazi, a capo e barre rovesce. La ricerca della riga END
# non scavalca un'altra riga BEGIN: ogni carattere si guarda una volta sola, anche con
# migliaia di intestazioni senza fine.
_CHIAVE_PRIVATA_RE = re.compile(
    r"-----BEGIN [A-Z0-9 ]{0,40}PRIVATE KEY(?: BLOCK)?-----"
    r"(?:(?:(?!-----BEGIN ).)*?-----END [A-Z0-9 ]{0,40}PRIVATE KEY(?: BLOCK)?-----"
    r"|[A-Za-z0-9+/=\s\\]*)",
    re.IGNORECASE | re.DOTALL)

# "NOME": "valore" e 'NOME': 'valore' (un JSON, un dizionario stampato da Python), che
# SECRET_RE non vede per la virgoletta dopo il nome: si toglie il valore fra virgolette e
# il testo resta un JSON valido (`redact` pulisce anche i file di scripts/esporta_storia.py).
# I numeri restano: un conteggio di token e' una misura, non un segreto.
_COPPIA_SEGRETA_RE = re.compile(
    r"(?i)([\"'](?=[A-Za-z0-9_-]*?(?:" + _NOMI_SEGRETI + r"))[A-Za-z0-9_-]+[\"']\s*:\s*)"
    r"(?:\"(?:[^\"\\\n]|\\.)*\"|'(?:[^'\\\n]|\\.)*')")

# Una sequenza di 40 o piu' caratteri dell'alfabeto base64 che sembra una chiave casuale:
# il corpo di una chiave rimasto senza le righe BEGIN ed END (journalctl mostra le ultime
# righe), una chiave di Binance da 64 caratteri senza il suo nome. Comincia dopo un
# carattere che non ne fa parte, o subito dopo un a capo scritto come \n (che resta).
_SEQUENZA_LUNGA_RE = re.compile(
    r"(?:(?<![A-Za-z0-9+/\\])|(?<=\\[nrt/]))[A-Za-z0-9+/]{40,}(?![A-Za-z0-9+/])")
_ESADECIMALI = frozenset("0123456789abcdefABCDEF")


def _tipo(c: str) -> int:
    """0 maiuscola, 1 minuscola, 2 cifra (si chiama solo su lettere e cifre)."""
    return 0 if c.isupper() else 1 if c.islower() else 2


def _sembra_una_chiave(s: str) -> bool:
    """Maiuscole, minuscole e cifre mescolate come in una chiave casuale. Restano gli hash
    (dei commit, dei file: solo cifre esadecimali), i numeri, le parole e i percorsi: in un
    percorso lettere e cifre stanno a blocchi (`data/futures/um/monthly/klines/BTCUSDT/1d/`),
    in una chiave cambiano tipo quasi a ogni carattere. La soglia, un cambio ogni quattro
    caratteri, e' misurata il 27 novembre 2026: nelle 777 risposte della macchina non toglie
    niente; nei file di testo del repository toglie solo 9 identificativi casuali di IPFS (un
    percorso dei dati di Binance arriva a un cambio ogni nove caratteri); toglie la riga del
    segreto di 20.000 chiavi Ed25519 su 20.000 e 100.000 righe casuali da 64 caratteri su
    100.000."""
    if not (any(c.isupper() for c in s) and any(c.islower() for c in s)
            and any(c.isdigit() for c in s)):
        return False
    if _ESADECIMALI.issuperset(s):
        return False
    cambi = sum(1 for a, b in zip(s, s[1:])
                if a.isalnum() and b.isalnum() and _tipo(a) != _tipo(b))
    return 4 * cambi >= len(s)


def redact(text: str) -> str:
    """Oscura cio' che somiglia a un segreto. Non e' una garanzia — e' l'ultima
    rete prima che qualcosa finisca in un repo. L'ordine conta: prima i blocchi delle
    chiavi private (SECRET_RE taglierebbe `NOME=-----BEGIN` al primo spazio e il corpo
    resterebbe), poi le coppie fra virgolette, i nomi e le sequenze lunghe."""
    testo = _CHIAVE_PRIVATA_RE.sub("[OSCURATO]", text or "")
    testo = _COPPIA_SEGRETA_RE.sub(r'\1"[OSCURATO]"', testo)
    testo = SECRET_RE.sub("[OSCURATO]", testo)
    return _SEQUENZA_LUNGA_RE.sub(
        lambda m: "[OSCURATO]" if _sembra_una_chiave(m.group(0)) else m.group(0), testo)


def truncate(text: str, limit: int = MAX_OUTPUT) -> str:
    """Tiene la TESTA e la CODA: l'inizio dice cosa e' partito, la fine perche' e'
    finito. Tagliare solo in fondo perderebbe proprio l'errore."""
    if len(text) <= limit:
        return text
    head, tail = text[: limit // 2], text[-limit // 2:]
    return (f"{head}\n\n[... {len(text) - limit} caratteri omessi "
            f"(testa e coda conservate) ...]\n\n{tail}")


def parse_allowlist(text: str) -> dict:
    """`chiave: comando` per riga, `#` per i commenti. Un `+args` in fondo alla riga
    consente argomenti aggiuntivi dalla richiesta.

    Formato volutamente banale: e' il file che decide cosa puo' girare su una
    macchina con le chiavi dell'exchange, e deve poter essere letto e verificato in
    dieci secondi da chi lo scrive.
    """
    out: dict = {}
    for raw in (text or "").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, cmd = line.split(":", 1)
        key, cmd = key.strip(), cmd.strip()
        allows_args = cmd.endswith("+args")
        if allows_args:
            cmd = cmd[: -len("+args")].strip()
        if key and cmd:
            out[key] = {"cmd": cmd, "args": allows_args}
    return out


def parse_request(text: str) -> tuple[str, list]:
    """(chiave, argomenti) da un file di richiesta. Prima riga utile = chiave, le
    successive = un argomento ciascuna."""
    lines = [l.strip() for l in (text or "").splitlines()]
    lines = [l for l in lines if l and not l.startswith("#")]
    if not lines:
        return "", []
    return lines[0], lines[1:]


def resolve(req_text: str, allow: dict) -> tuple[Optional[list], str]:
    """(comando da eseguire, motivo del rifiuto). Uno dei due e' sempre vuoto.

    Ogni rifiuto e' esplicito e finisce nel risultato: una richiesta ignorata in
    silenzio sarebbe indistinguibile da un agente fermo, e si aspetterebbe per ore
    una risposta che non arriva.
    """
    key, args = parse_request(req_text)
    if not key:
        return None, "richiesta vuota"
    entry = allow.get(key)
    if entry is None:
        return None, (f"'{key}' non e' nella lista bianca di questa macchina. "
                      f"Disponibili: {', '.join(sorted(allow)) or '(nessuna)'}")
    if args and not entry["args"]:
        return None, f"'{key}' non accetta argomenti (manca '+args' nella lista)"
    for a in args:
        if not ARG_RE.match(a):
            return None, (f"argomento rifiutato: {a!r}. Ammessi solo lettere, cifre "
                          f"e . _ : = / @ + -")
        # `..` passava il filtro dei caratteri (punto e barra sono innocui presi
        # singolarmente) ma insieme risalgono l'albero: con una voce che accetta un
        # percorso, `../../.env` sarebbe esattamente il file che non deve uscire.
        if ".." in a:
            return None, f"argomento rifiutato: {a!r} risale l'albero dei percorsi"
    return shlex.split(entry["cmd"]) + args, ""


def run(cmd: list, timeout: float = TIMEOUT_S, env: Optional[dict] = None) -> dict:
    """Esegue SENZA shell: `;`, pipe e backtick non hanno potere. Un timeout scaduto
    e' un esito, non un'eccezione — la risposta deve tornare comunque. `env` (per le aree) sostituisce tutto l'ambiente."""
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=APP_DIR, capture_output=True, text=True,
                           timeout=timeout, env=env)
        out = (p.stdout or "") + (("\n--- stderr ---\n" + p.stderr) if p.stderr else "")
        return {"code": p.returncode, "output": out, "seconds": time.time() - t0}
    except subprocess.TimeoutExpired as exc:
        partial = (exc.stdout or "") if isinstance(exc.stdout, str) else ""
        return {"code": 124, "output": partial + f"\n[TIMEOUT dopo {timeout:g}s]",
                "seconds": time.time() - t0}
    except Exception as exc:  # noqa: BLE001
        return {"code": 127, "output": f"[non eseguito: {exc}]",
                "seconds": time.time() - t0}


def render(name: str, req_text: str, cmd: Optional[list], refusal: str,
           result: Optional[dict], when: str) -> str:
    """Il file di risposta. Contiene il comando ESEGUITO, non quello chiesto: se i
    due divergessero, leggere il secondo darebbe una falsa sicurezza."""
    L = [f"# {name}", "", f"_eseguito: {when}_", ""]
    key, args = parse_request(req_text)
    # anche richiesta e motivo del rifiuto passano dall'oscuramento: una richiesta e' un testo che finisce nel repository pubblico (C330)
    L.append(redact(f"**richiesta:** `{key}`" + (f" `{' '.join(args)}`" if args else "")))
    if refusal:
        L += ["", redact(f"**RIFIUTATA:** {refusal}"), ""]
        return "\n".join(L)
    L += [f"**eseguito:** `{' '.join(cmd or [])}`",
          f"**esito:** codice {result['code']} in {result['seconds']:.1f}s", "",
          "```", truncate(redact(result["output"]).rstrip()) or "(nessun output)",
          "```", ""]
    return "\n".join(L)


def _cartella_sicura(percorso: str) -> bool:
    """Una cartella del canale vale solo se e' una cartella vera dentro `ops/` e nessun pezzo del percorso, da lei fino a `ops/`
    compresa, e' un collegamento (C330): un collegamento farebbe leggere o scrivere altrove sulla macchina."""
    base = os.path.abspath(os.path.join(APP_DIR, "ops"))
    p = os.path.abspath(percorso)
    if not (p == base or p.startswith(base + os.sep)) or not os.path.isdir(p):
        return False
    while True:
        if os.path.islink(p):
            return False
        if p == base:
            return True
        p = os.path.dirname(p)


def pending(req_dir: str = REQ_DIR, res_dir: str = RES_DIR) -> list:
    """Richieste senza risposta. Il file di risposta E' lo stato: niente database,
    niente marcatori da tenere allineati, e un riavvio non perde nulla."""
    if os.path.exists(req_dir) and not _cartella_sicura(req_dir):
        print(f"[ops] {os.path.relpath(req_dir, APP_DIR)} non e' una cartella vera dentro ops/: la salto")
        return []
    try:
        reqs = sorted(f for f in os.listdir(req_dir) if not f.startswith("."))
    except (FileNotFoundError, NotADirectoryError):
        return []
    done = set(os.listdir(res_dir)) if _cartella_sicura(res_dir) else set()
    return [f for f in reqs if f"{os.path.splitext(f)[0]}.md" not in done]


def leggi_richiesta(percorso: str) -> tuple[str, str]:
    """(testo, motivo del rifiuto). Si legge solo un file normale, senza seguire collegamenti, al massimo MAX_RICHIESTA byte: un
    collegamento alle chiavi finirebbe altrimenti nella risposta pubblica (C330)."""
    try:
        fd = os.open(percorso, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    except OSError as exc:
        return "", f"richiesta non leggibile come file normale ({type(exc).__name__}): non si apre"
    try:
        import stat
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            return "", "la richiesta non e' un file normale: non si apre"
        dati = os.read(fd, MAX_RICHIESTA + 1)
    finally:
        os.close(fd)
    if len(dati) > MAX_RICHIESTA:
        return "", f"richiesta piu' lunga di {MAX_RICHIESTA} byte: non si esegue"
    return dati.decode("utf-8", errors="replace"), ""


def canali() -> list:
    """(area, cartella delle richieste, cartella delle risposte, lista bianca) di ogni canale: prima le crypto (lista `ops/allowlist`,
    com'era), poi ogni `ops/aree/<area>/requests` con un nome d'area valido e la lista dell'area FUORI dal repository (`OPS_ETC`)."""
    out = [("crypto", REQ_DIR, RES_DIR, ALLOWLIST)]
    if not _cartella_sicura(AREE_DIR):
        return out
    try:
        nomi = sorted(os.listdir(AREE_DIR))
    except OSError:
        return out
    for area in nomi:
        req = os.path.join(AREE_DIR, area, "requests")
        if not AREA_RE.fullmatch(area) or area == "crypto":
            print(f"[ops] ops/aree/{area!r}: nome d'area non valido, la salto")
            continue
        if _cartella_sicura(req):
            out.append((area, req, os.path.join(AREE_DIR, area, "results"), os.path.join(OPS_ETC, f"allowlist.{area}")))
    return out


def carica_lista(percorso: str) -> tuple[Optional[dict], str]:
    """(voci, avviso); voci None = oggi non si sa se la lista vale (git non risponde): il canale si salta senza rispondere, e la
    richiesta resta per il giro dopo (C333). La lista vale solo se sta sulla macchina e NON nel repository: una lista committata la
    potrebbe scrivere chiunque possa committare (prima proprieta' del canale), quindi se git la traccia si rifiuta tutto. Senza lista
    si rifiuta tutto (comportamento voluto)."""
    if not os.path.lexists(percorso):
        return {}, ("nessuna lista bianca per questo canale: ogni richiesta viene rifiutata (e' il comportamento voluto: senza "
                    "approvazione esplicita non si esegue nulla)")
    rifiuto = ("la lista bianca di questo canale e' un collegamento o non e' un file normale: non vale, rifiuto tutto (C342)")
    if os.path.islink(percorso):
        return {}, rifiuto
    p = os.path.abspath(percorso)
    radice = os.path.abspath(APP_DIR)
    if p == radice or p.startswith(radice + os.sep):
        # dentro il repository: la cartella deve essere vera (niente collegamenti fino a ops/) e il controllo di git si fa sul percorso
        # COSI' COM'E', non su quello risolto (C342); solo il codice 1 vuol dire «non tracciata» (C333)
        if not _cartella_sicura(os.path.dirname(p)):
            return {}, rifiuto
        code, _ = _git("ls-files", "--error-unmatch", "--", os.path.relpath(p, radice))
        if code == 0:
            return {}, ("la lista bianca di questo canale e' nel repository: non vale, rifiuto tutto (deve stare solo sulla macchina, "
                        "ignorata da git)")
        if code != 1:
            return None, "git non risponde: non so se la lista e' nel repository, salto il canale per questo giro"
    try:
        fd = os.open(p, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    except OSError:
        return {}, rifiuto
    with os.fdopen(fd, "rb") as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
            return {}, rifiuto
        return parse_allowlist(f.read(1_000_000).decode("utf-8", "replace")), ""


def _scrivi(percorso: str, testo: str) -> None:
    """Scrive un file dell'agente (risposta, battito) senza mai seguire un collegamento: un collegamento committato al posto del file
    farebbe riscrivere a root un file qualunque, per esempio le chiavi (C344). Il collegamento si toglie (si toglie solo lui)."""
    if os.path.islink(percorso):
        os.unlink(percorso)
    fd = os.open(percorso, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | getattr(os, "O_NOFOLLOW", 0), 0o644)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(testo)


def _utente_area(area: str) -> str:
    """L'utente di sistema separato di un'area (C331), da `<OPS_ETC>/utente.<area>`; vuoto se non c'e', se non esiste sulla macchina o
    se e' root (C345)."""
    try:
        with open(os.path.join(OPS_ETC, f"utente.{area}"), encoding="utf-8") as f:
            u = f.read().strip()
    except OSError:
        return ""
    if not re.fullmatch(r"[a-z_][a-z0-9_-]{0,31}", u):
        return ""
    try:
        import pwd
        return "" if pwd.getpwnam(u).pw_uid == 0 else u
    except (KeyError, ImportError):
        return ""


def _ambiente_area(area: str) -> dict:
    """L'ambiente ridotto di un comando di un'area (C331): niente delle chiavi dell'agente, solo il minimo e il file dell'area."""
    env = {k: os.environ[k] for k in ("PATH", "LANG", "TZ") if k in os.environ}
    env["HOME"] = "/nonexistent"
    try:
        with open(os.path.join(OPS_ETC, f"env.{area}"), encoding="utf-8") as f:
            for riga in f:
                riga = riga.strip()
                if riga and not riga.startswith("#") and "=" in riga:
                    k, v = riga.split("=", 1)
                    if re.fullmatch(r"[A-Z_][A-Z0-9_]*", k.strip()):
                        env[k.strip()] = v.strip()
    except OSError:
        pass
    return env


GIT_TIMEOUT_S = float(os.getenv("OPS_GIT_TIMEOUT_S", "120"))


def _git(*args: str) -> tuple[int, str]:
    """Un comando git, SEMPRE con un tetto di tempo.

    Senza `timeout` un `fetch` o un `push` su una connessione che non risponde
    blocca il processo per sempre. E il servizio e' `Type=oneshot`, per cui systemd
    NON applica un timeout di avvio di default: la unit resta in `activating`, e il
    timer `OnUnitActiveSec` non fa ripartire una unit che non si e' mai disattivata.
    Un solo git appeso spegneva il canale in modo permanente e silenzioso — il
    guasto peggiore possibile per un agente che deve funzionare senza nessuno.
    """
    try:
        p = subprocess.run(["git", *args], cwd=APP_DIR, capture_output=True,
                           text=True, timeout=GIT_TIMEOUT_S)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired:
        return 124, (f"git {' '.join(args[:2])} non ha risposto entro "
                     f"{GIT_TIMEOUT_S:g}s (rete?)")
    except Exception as exc:  # noqa: BLE001
        return 127, f"git non eseguibile: {exc}"


def rebase_in_progress(git_dir: str) -> bool:
    """True se c'e' un rebase interrotto a meta'.

    E' successo davvero: `pull --rebase --autostash` ha trovato un conflitto
    riapplicando lo stash, si e' fermato lasciando l'HEAD staccato e la cartella
    `rebase-merge` sul disco. Da quel momento OGNI giro successivo falliva con "there
    is already a rebase-merge directory" — un blocco permanente che l'agente si era
    procurato da solo e da cui non poteva uscire senza una mano umana.

    Un processo automatico non deve poter arrivare in uno stato da cui non sa
    uscire: se lo trova, lo abbandona e riparte.
    """
    return any(os.path.isdir(os.path.join(git_dir, d))
               for d in ("rebase-merge", "rebase-apply"))


def branch_problem(code: int, head: str) -> str:
    """Perche' NON si puo' lavorare con questo HEAD, o stringa vuota se si puo'.

    L'HEAD staccato e' il caso pericoloso, e non perche' il pull fallisce: perche'
    i commit fatti li' non appartengono a nessun ramo. L'agente eseguirebbe, si
    scriverebbe le risposte, le committerebbe — e sparirebbero al primo checkout,
    senza che nessuno veda un errore. Meglio non fare niente e dirlo.
    """
    b = (head or "").strip()
    if code != 0:
        return "impossibile leggere il ramo corrente"
    if not b or b == "HEAD":
        return ("HEAD STACCATO: i commit fatti qui non appartengono a nessun ramo e "
                "andrebbero persi. Nessuna richiesta e' stata eseguita. Correggi con: "
                "git checkout claude/brave-albattani-1b12fv")
    return ""


def foreign_changes(porcelain: str) -> list:
    """File modificati che NON appartengono all'agente.

    L'agente possiede solo `ops/`. Qualunque altra modifica locale e' roba che non
    ha scritto lui — nella pratica `docs/state.md`, che e' tracciato e viene
    riscritto sia dalla GitHub Action sia da chi lancia state_snapshot a mano. Basta
    quel file sporco per bloccare l'avanzamento veloce, e da li' in poi il canale
    non riceve piu' nulla.
    """
    out = []
    for riga in (porcelain or "").splitlines():
        percorso = riga[3:].strip().split(" -> ")[-1].strip('"')
        if percorso and not percorso.startswith("ops/"):
            out.append(percorso)
    return out


def riconcilia(branch: str) -> bool:
    """USCITA AUTONOMA DALLA DIVERGENZA. Il guasto che ha zittito il canale non era
    un errore: era l'assenza di una via d'uscita.

    L'avanzamento veloce fallisce per due motivi, e vanno trattati diversamente:
      * FILE LOCALI SPORCHI che l'agente non ha scritto (tipicamente docs/state.md,
        generato altrove): si buttano. Non sono suoi e non c'e' niente da salvare.
      * COMMIT LOCALI suoi (le risposte non ancora spedite): NON si buttano. Si
        rimettono in fila sopra il remoto con un rebase.

    Il rebase e' proprio cio' che una volta ha incastrato tutto, quindi qui e'
    diverso: niente autostash (l'abbiamo appena tolto di mezzo pulendo) e, se
    fallisce, si ABORTA subito. Restare a meta' e' l'unico esito inaccettabile —
    da li' non si esce senza una persona, e la persona puo' non esserci per giorni.
    """
    code, out = _git("status", "--porcelain")
    estranei = foreign_changes(out) if code == 0 else []
    if estranei:
        print(f"[ops] scarto modifiche locali non mie: {', '.join(estranei[:5])}")
        _git("checkout", "--", *estranei)

    code, out = _git("merge", "--ff-only", f"origin/{branch}")
    if code == 0:
        print("[ops] riallineato dopo la pulizia")
        return True

    code, out = _git("rebase", "--no-autostash", f"origin/{branch}")
    if code == 0:
        print("[ops] commit locali rimessi in fila sopra il remoto")
        return True
    print(f"[ops] rebase fallito ({out.strip()[:120]}): abortisco per non restare "
          f"a meta'")
    _git("rebase", "--abort")
    return False


HEARTBEAT = os.path.join(APP_DIR, "ops", "heartbeat.md")
HEARTBEAT_EVERY_S = float(os.getenv("OPS_HEARTBEAT_MINUTES", "60")) * 60


def heartbeat_due(last_ts: float, now: float,
                  every_s: float = HEARTBEAT_EVERY_S) -> bool:
    """Se e' ora di lasciare un segno di vita.

    Senza battito il silenzio e' AMBIGUO: "l'agente e' morto" e "non c'era niente da
    fare" si leggono allo stesso modo da fuori, e per distinguerli servirebbe
    proprio la macchina a cui non si ha accesso. Un file aggiornato a intervalli
    regolari trasforma l'assenza di notizie in un'informazione: se il battito si
    ferma, il canale e' caduto — e si sa QUANDO.

    Non a ogni giro: sarebbero millequattrocento commit al giorno. Un'ora basta a
    distinguere "morto" da "in attesa" senza sommergere la storia del repo.
    """
    return (now - max(0.0, last_ts)) >= every_s


def write_heartbeat(branch: str, pendenti: int, now: float) -> None:
    """Un file piccolo con l'ora e lo stato. Non serve a chi guarda la macchina —
    serve a chi puo' vedere SOLO git. Dal 28 set 2026 lo stesso battito va anche
    su Firebase (`battito_firebase`), perche' il controllo orario e la dashboard
    lo vedano senza leggere il repo."""
    from datetime import datetime, timezone
    quando = datetime.fromtimestamp(now, timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    _scrivi(HEARTBEAT, f"# agente ops: vivo\n\n_ultimo giro: {quando}_\n\n"
                       f"- ramo: `{branch}`\n"
                       f"- richieste in attesa: {pendenti}\n\n"
                       f"Se questa data smette di avanzare, il canale e' caduto: da fuori\n"
                       f"il silenzio non si distinguerebbe da 'niente da fare'.\n")
    battito_firebase(branch, pendenti, now)


BATTITO_PATH = "/ops/battito"
BATTITO_TIMEOUT_S = float(os.getenv("OPS_BATTITO_TIMEOUT_S", "20"))


def _scrivi_battito(valore: dict) -> None:
    """La scrittura vera, col client Firebase del progetto. Import PIGRO: e'
    pesante (firebase_admin, la configurazione del bot) e l'agente gira ogni
    minuto, mentre il battito serve una volta l'ora."""
    from bot.core.firebase_client import get_firebase
    fb = get_firebase()
    if fb.set_rtdb(BATTITO_PATH, valore) is False:
        print("[ops] battito su Firebase non scritto: client non collegato "
              "(FIREBASE_SERVICE_ACCOUNT?) o RTDB muto")


def battito_firebase(branch: str, pendenti: int, now: float,
                     timeout_s: float = BATTITO_TIMEOUT_S) -> None:
    """IL BATTITO SU FIREBASE (28 set 2026): `rtdb:/ops/battito = {at, pendenti,
    ramo}`. Il controllo orario lo legge (`salute.ops_battito_at`, anomalia
    OPS_FERMO oltre 3 ore) e la dashboard dice «canale ops: vivo (12 min fa)»:
    prima il battito viveva solo in `ops/heartbeat.md`, e per sapere se il canale
    era vivo bisognava leggere git.

    FAIL-OPEN, e con un tetto di tempo: il canale non deve mai fermarsi per il
    battito. La scrittura gira in un thread demone e si aspetta al massimo
    `timeout_s`; qualunque errore (client assente, credenziali, rete) si stampa
    e basta."""
    import threading
    valore = {"at": float(now), "pendenti": int(pendenti), "ramo": str(branch)}
    errori: list = []

    def _lavoro():
        try:
            _scrivi_battito(valore)
        except Exception as exc:  # noqa: BLE001
            errori.append(exc)

    try:
        t = threading.Thread(target=_lavoro, name="battito-firebase", daemon=True)
        t.start()
        t.join(timeout_s)
        if t.is_alive():
            print(f"[ops] battito su Firebase: nessuna risposta entro {timeout_s:g}s, "
                  f"vado avanti")
        elif errori:
            print(f"[ops] battito su Firebase non scritto ({errori[0]}): vado avanti")
    except Exception as exc:  # noqa: BLE001
        print(f"[ops] battito su Firebase non scritto ({exc}): vado avanti")


def ahead_count(out: str) -> int:
    """Quanti commit locali non sono ancora su GitHub. Serve a decidere se ritentare
    una spedizione fallita: senza questo conteggio, l'unico modo di accorgersi che
    una risposta e' rimasta ferma sarebbe non vederla arrivare."""
    try:
        return int((out or "0").strip().split()[0])
    except (ValueError, IndexError):
        return 0


def push_pending(branch: str) -> bool:
    """Spedisce TUTTO cio' che e' rimasto indietro. Chiamata SEMPRE, anche nei giri
    senza lavoro: un push fallito ieri non ha nessun altro momento per riuscire.

    Copre entrambi i modi in cui una risposta puo' restare ferma sulla macchina:
    scritta ma non committata (il processo e' stato ucciso a meta' — succede se
    systemd chiude il servizio prima della fine) e committata ma non spedita (il
    push e' fallito). Prima ne copriva zero: `pending()` vedeva la richiesta come
    evasa e si usciva subito, e quella risposta non sarebbe mai piu' partita.
    """
    # risposte scritte ma mai committate (e il battito, se aggiornato)
    # solo cartelle che esistono: un percorso che non c'e' fa fallire tutto il `git add`, e allora non partirebbe
    # nessuna risposta, nemmeno quelle delle crypto
    aree = []
    if _cartella_sicura(AREE_DIR):
        for area in sorted(os.listdir(AREE_DIR)):
            res = os.path.join(AREE_DIR, area, "results")
            if AREA_RE.fullmatch(area) and _cartella_sicura(res):
                aree.append(os.path.relpath(res, APP_DIR))
    percorsi = ["ops/results", "ops/heartbeat.md"] + aree
    percorsi = [p for p in percorsi if os.path.exists(os.path.join(APP_DIR, p))] or ["ops/heartbeat.md"]
    code, out = _git("status", "--porcelain", "--", *percorsi)
    if code == 0 and out.strip():
        _git("add", "--", *percorsi)
        _git("-c", "user.email=ops@localhost", "-c", "user.name=ops-agent",
             "commit", "-m", "ops: risposte e battito [skip ci]")

    code, out = _git("rev-list", "--count", f"origin/{branch}..HEAD")
    n = ahead_count(out) if code == 0 else 0
    if n <= 0:
        return True
    code, out = _git("push")
    if code != 0:
        print(f"[ops] {n} risposte ancora da spedire, push fallito: "
              f"{out.strip()[:160]}{_git_hint()}")
        return False
    print(f"[ops] spedite {n} risposte rimaste indietro")
    return True


def _git_hint() -> str:
    """Perche' git puo' fallire QUI e non a mano. Senza questa riga il sintomo e'
    'l'agente non risponde', che manda a cercare nel posto sbagliato."""
    home = os.environ.get("HOME")
    if not home or home == "/":
        return (" — HOME non e' impostato in questo servizio, quindi git non trova "
                "ne' ~/.gitconfig ne' le credenziali. Aggiungi 'Environment=HOME=/root' "
                "alla unit (o rilancia scripts/install_ops_agent.sh)")
    if not os.path.exists(os.path.join(home, ".git-credentials")):
        return (f" — non ci sono credenziali salvate in {home}/.git-credentials, e un "
                f"servizio non puo' rispondere a una richiesta di password. Salvale "
                f"una volta con: git config credential.helper store && git push")
    return f" (HOME={home})"


def elabora(area: str, req_dir: str, res_dir: str, lista: str, nomi: list) -> None:
    """Le richieste di un canale, ognuna con la lista bianca della SUA area; i comandi delle aree (non delle crypto) girano con un
    utente separato e un ambiente ridotto, o non girano (C331)."""
    from datetime import datetime, timezone
    allow, avviso = carica_lista(lista)
    if allow is None:
        print(f"[ops] {area}: {avviso}")
        return
    if avviso:
        print(f"[ops] {area}: {avviso}")
    utente = "" if area == "crypto" else _utente_area(area)
    if not os.path.isdir(res_dir):
        os.makedirs(res_dir, exist_ok=True)
    if not _cartella_sicura(res_dir):
        print(f"[ops] {area}: la cartella delle risposte non e' una cartella vera dentro ops/: salto il canale")
        return
    for name in nomi:
        req_text, refusal = leggi_richiesta(os.path.join(req_dir, name))
        cmd = None
        if not refusal:
            cmd, refusal = resolve(req_text, allow)
            if avviso and not allow and refusal != "richiesta vuota":
                refusal = avviso
            if cmd and area != "crypto":
                if not utente:
                    cmd, refusal = None, (f"l'area «{area}» non ha ancora un utente di sistema separato sulla macchina: i suoi comandi "
                                          f"non girano (regole comuni, punto 6)")
                elif os.geteuid() != 0:
                    cmd, refusal = None, ("l'agente della macchina non gira come root: non puo' passare all'utente dell'area, i comandi "
                                          "delle aree non girano (C343)")
                else:
                    cmd = ["runuser", "-u", utente, "--"] + cmd
        print(f"[ops] {area}/{name}: " + (f"RIFIUTATA ({refusal})" if refusal else " ".join(cmd)))
        res = run(cmd, env=_ambiente_area(area) if area != "crypto" else None) if cmd else None
        when = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        body = render(name, req_text, cmd, refusal, res, when)
        _scrivi(os.path.join(res_dir, f"{os.path.splitext(name)[0]}.md"), body)


def _riavvia_il_bot() -> bool:
    """La voce `riavvia-bot` della lista bianca di questa macchina (mai un comando scritto nel repository); falso se non c'e' o fallisce."""
    lista, _ = carica_lista(ALLOWLIST)
    cmd, _ = resolve("riavvia-bot", lista or {})
    return bool(cmd) and run(cmd, timeout=60).get("code") == 0


def guardia() -> None:
    """La guardia del bot a ogni minuto (`scripts/guardia.py`): il bot appeso e il disco quasi pieno al telefono. Non ferma mai l'agente."""
    try:
        from scripts import guardia as g
        g.controlla(riavvia_bot=_riavvia_il_bot)
    except Exception as exc:  # noqa: BLE001
        print(f"[ops] guardia non riuscita ({type(exc).__name__}): vado avanti")


def main() -> int:
    guardia()          # prima di git: un repository bloccato non deve spegnere la guardia
    # 1) prendi le richieste nuove. Senza questo l'agente lavorerebbe su una copia
    # vecchia del repo e non vedrebbe mai nulla.
    # PRIMA di tutto: si e' su un ramo? Un HEAD staccato fa fallire il pull, ma il
    # danno vero verrebbe dopo — le risposte committate su nessun ramo spariscono
    # al primo checkout, e nel log si sarebbe visto solo un errore di pull.
    # Un rebase lasciato a meta' blocca ogni operazione successiva, per sempre.
    # Si abbandona: `--quit` scarta lo stato del rebase e LASCIA l'HEAD dov'e',
    # che e' esattamente cio' che serve qui (le risposte gia' committate restano).
    if rebase_in_progress(os.path.join(APP_DIR, ".git")):
        print("[ops] trovato un rebase interrotto: lo abbandono per non restare "
              "bloccato a ogni giro")
        _git("rebase", "--quit")

    code, head = _git("rev-parse", "--abbrev-ref", "HEAD")
    problema = branch_problem(code, head)
    if problema:
        print(f"[ops] {problema}")
        return 1
    branch = head.strip()

    # NIENTE rebase automatico. Era la fonte del blocco: un conflitto durante il
    # riapplico dello stash lascia il repo a meta' e nessuno la' fuori puo'
    # risolverlo. Un avanzamento veloce o niente — se non e' possibile si prosegue
    # comunque, perche' i commit locali (le risposte) vanno spinti lo stesso.
    _git("fetch", "origin", branch)
    code, out = _git("merge", "--ff-only", f"origin/{branch}")
    if code != 0:
        print(f"[ops] niente avanzamento veloce ({out.strip()[:120]}){_git_hint()}")
        riconcilia(branch)

    try:
        lavoro = [(c, pending(c[1], c[2])) for c in canali()]
    except Exception as exc:  # noqa: BLE001  (il battito e la spedizione vanno fatti comunque, C334)
        print(f"[ops] canali non letti ({type(exc).__name__}): solo le crypto in questo giro")
        lavoro = [(c, pending(c[1], c[2])) for c in canali()[:1]]
    todo = [n for _, nomi in lavoro for n in nomi]
    # il battito PRIMA di qualunque uscita anticipata: e' proprio nei giri senza
    # lavoro che serve dire "sono vivo".
    try:
        ultimo = os.path.getmtime(HEARTBEAT) if os.path.exists(HEARTBEAT) else 0.0
        if heartbeat_due(ultimo, time.time()):
            write_heartbeat(branch, len(todo), time.time())
    except Exception as exc:  # noqa: BLE001
        print(f"[ops] battito non scritto ({exc}): non e' un motivo per fermarsi")

    if not todo:
        # NIENTE DA FARE non vuol dire niente da SPEDIRE. Se un push era fallito, la
        # risposta e' gia' scritta e committata: al giro dopo `pending()` la vede
        # come evasa e prima si usciva subito, senza mai ritentare. La risposta
        # restava per sempre sulla macchina — e chi l'aspettava non vedeva ne' un
        # risultato ne' un errore. Il tentativo di spedizione va fatto SEMPRE.
        push_pending(branch)
        return 0
    for (area, req_dir, res_dir, lista), nomi in lavoro:
        if nomi:
            try:
                elabora(area, req_dir, res_dir, lista, nomi)
            except Exception as exc:  # noqa: BLE001  (un canale rotto non ferma gli altri, C334)
                print(f"[ops] {area}: canale saltato per un errore ({type(exc).__name__}: {str(exc)[:160]})")

    # 2) rimanda indietro le risposte. `[skip ci]` per non innescare workflow.
    # UN SOLO PUNTO che committa e spedisce, usato sia qui sia nei giri senza
    # lavoro: due percorsi diversi vorrebbero dire due modi di dimenticarsi qualcosa.
    push_pending(branch)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
