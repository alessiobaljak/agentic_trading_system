"""Installa sulla macchina la versione delle azioni ordinata dalla sessione principale (il proprietario, 31 dicembre 2026: «voglio che le faccia tu in autonomia [...] un agente dedicato a quello con un compito
preciso e che esegue quello che tu o la sessione master propone ma che non può da solo decidere di installare rimuovere o altre cose»).

Lo lancia solo `scripts/ops_agent.py` (voce `installa-azioni` della lista permessa, senza argomenti). Cosa installare non lo sceglie chi chiede: sta in `ops/installazioni/azioni.json`, scritto dalla sessione
principale dopo l'APPROVE del guardiano degli ordini (live-path-reviewer). **Per ora solo il secondo demo** (`demo2`): il primo si installa a mano finché la sua prova non carica davvero strategia e librerie
(revisione `reviews/reports/2026-12-31-installatore.md`, C526).

Prima di toccare qualcosa controlla che: l'ordine sia di oggi o di ieri; la versione sia già nel ramo; **i file che si installano siano proprio quelli rivisti**, cioè uguali a com'erano quando è stato salvato
l'ultimo rapporto del guardiano; le chiavi sulla macchina siano solo di conti demo; non siano i minuti in cui i demo comprano e vendono; quella versione non sia già in uso. Poi prepara la versione esatta in una
cartella a parte (non quello che c'è nel ramo in quel momento), lancia l'installatore di sempre senza le chiavi del bot nell'ambiente, prova tutto senza ordini e, **se la prova non riesce, rimette quello che
c'era**. Se la macchina si spegne a metà, la volta dopo la prima cosa è rimettere quello che c'era. Non accende e non spegne nessun timer.

Uscita: 0 installata o già installata, 1 non installata (resta la versione di prima), 3 non adesso (riprovare più tardi)."""
from __future__ import annotations

import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, Optional
from zoneinfo import ZoneInfo

RADICE = Path(__file__).resolve().parents[1]
ORDINE = RADICE / "ops" / "installazioni" / "azioni.json"
MEMORIA = Path("/var/lib/trading-installazioni")          # `azioni.json`: l'ultima installata; `in_corso/`: quello che c'era, finché non c'è l'esito
CHIAVI = (Path("/etc/trading-stock/alpaca.env"), Path("/etc/trading-stock/alpaca2.env"))
SOLO_DEMO = "https://paper-api.alpaca.markets"
BASE = Path("/opt/trading-stock-demo2")                   # `attuale` (collegamento) -> `v-<data>`
SERVIZI = Path("/etc/systemd/system")
INSTALLATORE = "stock/demo2/macchina/installa_demo2.sh"
ELENCO = "stock/demo2/macchina/file.txt"                  # i file che l'installatore copia
RAPPORTI = ("stock/revisioni/", "reviews/reports/")
VALE_ORE = 48
# ora di New York: i giri del secondo demo (12:33, 12:43, 15:33, 15:43), con il tempo di un'installazione prima e un margine dopo
NON_ADESSO = (((12, 10), (12, 55)), ((15, 10), (16, 10)))
AMBIENTE = {"HOME": "/root", "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin", "LANG": "C.UTF-8", "TERM": "dumb"}
PROVA = "trading-stock-demo2-prova.service"
TEMPO_S = 780.0                            # tutto compreso: `ops_agent` ferma una richiesta a 900 secondi, e deve restare il tempo di rimettere la versione di prima
CARTELLA_LAVORO = Path("/var/tmp")
PREFISSO = "installa-azioni-"


class No(Exception):
    """Non si installa; il testo dice perché. ``codice`` 3 se basta riprovare più tardi."""

    def __init__(self, testo: str, codice: int = 1) -> None:
        super().__init__(testo)
        self.codice = codice


def comando(cmd: list, timeout: float = 300, cartella: Optional[Path] = None) -> tuple:
    """(codice, uscita ed errori insieme), senza le chiavi del bot nell'ambiente e senza nessuno che possa rispondere a una domanda."""
    p = subprocess.Popen(cmd, cwd=cartella, env=AMBIENTE, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True)
    try:
        testo, _ = p.communicate(timeout=timeout)
        return p.returncode, testo or ""
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)               # anche i programmi lanciati dall'installatore, o continuerebbero a scrivere mentre si rimette la versione di prima
        p.communicate()
        return 124, f"fermo da oltre {timeout:.0f} secondi"


def _git(radice: Path) -> list:
    return ["git", "-c", f"safe.directory={radice}", "-C", str(radice)]


def scrivi(file: Path, dati: bytes) -> None:
    """Un file intero o niente: a disco pieno resta quello di prima."""
    tmp = file.with_name(f"{file.name}.nuovo")
    try:
        tmp.write_bytes(dati)
        os.replace(tmp, file)
    finally:
        tmp.unlink(missing_ok=True)


def _json(file: Path) -> dict:
    """Vuoto se manca o è rovinato."""
    try:
        x = json.loads(file.read_text(encoding="utf-8"))
        return x if isinstance(x, dict) else {}
    except (OSError, ValueError):
        return {}


# ---- i controlli: niente si tocca prima che siano tutti a posto ----
def leggi_ordine(file: Path, adesso: datetime) -> dict:
    o = _json(file)
    if not o:
        raise No("nessun ordine d'installazione da eseguire")
    if o.get("area") != "azioni" or not re.fullmatch(r"[0-9a-f]{40}", str(o.get("commit"))):
        raise No("ordine scritto male: servono l'area «azioni» e la versione intera, 40 lettere e cifre")
    if o.get("parti") != ["demo2"]:
        raise No("ordine scritto male: «parti» può essere solo [\"demo2\"], il primo demo si installa a mano")
    if not str(o.get("ordinata_da") or "").strip() or not str(o.get("cosa") or "").strip():
        raise No("ordine scritto male: manca chi l'ha dato o cosa cambia")
    try:
        eta = adesso - datetime.fromisoformat(str(o["ordinata"]).replace("Z", "+00:00"))
    except (KeyError, ValueError, TypeError):
        raise No("ordine scritto male: manca l'ora") from None
    if not timedelta(minutes=-5) <= eta <= timedelta(hours=VALE_ORE):
        raise No(f"ordine del {o['ordinata']}: vale {VALE_ORE} ore, serve un ordine nuovo")
    return o


def controlla_versione(o: dict, radice: Path, esegui: Callable = comando) -> None:
    """La versione è nel ramo, il rapporto dice APPROVE e i file che si installano sono quelli di quando il rapporto è stato salvato: né prima né dopo (C525)."""
    git, commit = _git(radice), o["commit"]
    if esegui([*git, "cat-file", "-e", f"{commit}^{{commit}}"])[0] or esegui([*git, "merge-base", "--is-ancestor", commit, "HEAD"])[0]:
        raise No("la versione ordinata non è nel ramo")
    r = str(o.get("revisione") or "")
    if ".." in r or not r.startswith(RAPPORTI) or not r.endswith(".md"):
        raise No("l'ordine non dice dov'è il rapporto del guardiano degli ordini")
    codice, testo = esegui([*git, "show", f"HEAD:{r}"])
    # la riga fissa la scrive il guardiano e deve essere l'ultima: una passata aggiunta dopo la toglie di mezzo; senza, basta l'APPROVE se nel rapporto non c'è nessuna richiesta di correzioni
    if codice or not (re.search(r"^\W*INSTALLABILE: demo2\W*\Z", testo, re.M) or (re.search(r"\bAPPROVE\b", testo) and "REQUEST CHANGES" not in testo)):
        raise No(f"il rapporto {r} manca o non approva l'installazione del secondo demo")
    _, rivista = esegui([*git, "log", "-1", "--format=%H", "--", r])
    codice, elenco = esegui([*git, "show", f"{commit}:{ELENCO}"])
    file = [x.strip() for x in elenco.splitlines() if x.strip()]
    if codice or not file or not re.fullmatch(r"[0-9a-f]{40}", rivista.strip()):
        raise No("non riesco a confrontare la versione con quella rivista")
    codice, diversi = esegui([*git, "diff", "--name-only", rivista.strip(), commit, "--", *file, str(Path(ELENCO).parent), ":(exclude,glob)**/test_*.py", ":(exclude,glob)**/*.md"])
    if codice or diversi.strip():
        raise No(f"la versione ordinata non è quella rivista dal guardiano, cambiano: {', '.join(diversi.split()[:6]) or 'confronto non riuscito'}")


def solo_conti_demo() -> None:
    """Le chiavi già sulla macchina sono di conti demo. Del file si legge solo l'indirizzo, che non è un segreto."""
    for f in CHIAVI:
        if f.exists():
            indirizzi = [r.split("=", 1)[1].strip().rstrip("/") for r in f.read_text(encoding="utf-8").splitlines() if r.startswith("APCA_BASE_URL=")]
            if indirizzi != [SOLO_DEMO]:
                raise No(f"{f.name}: l'indirizzo non è quello del conto demo. Da qui non si installa mai su un conto vero")


def non_adesso(adesso: datetime) -> None:
    ny = adesso.astimezone(ZoneInfo("America/New_York"))
    for (h1, m1), (h2, m2) in NON_ADESSO:
        if ny.weekday() < 5 and h1 * 60 + m1 <= ny.hour * 60 + ny.minute < h2 * 60 + m2:
            raise No(f"sono le {ny:%H:%M} di New York: a quest'ora i demo comprano e vendono. Riprovare dopo le {h2}:{m2:02d}", 3)


def in_uso(commit: str) -> bool:
    """Quella versione è già in uso: lo dice il file scritto dall'installatore, non solo la nostra memoria (il proprietario può averne rimessa un'altra a mano)."""
    try:
        breve = (BASE / "attuale" / "codice" / "VERSIONE").read_text(encoding="utf-8").split(",")[0].strip()
    except OSError:
        return False
    return len(breve) >= 7 and commit.startswith(breve) and _json(MEMORIA / "azioni.json").get("commit") == commit


# ---- quello che c'era, per rimetterlo ----
def _versioni() -> list:
    return sorted(p.name for p in BASE.glob("v-*") if p.is_dir() and not p.is_symlink())


def _servizi() -> list:
    return sorted(f for f in SERVIZI.glob("trading-stock-demo2*") if f.is_file() and f.suffix in (".service", ".timer"))


def finito() -> None:
    """Con un nome nuovo in un colpo solo, poi si cancella: a metà di una cancellazione resterebbe una memoria senza stato, e ogni ordine dopo si fermerebbe lì."""
    via = MEMORIA / "in_corso.finito"
    shutil.rmtree(via, ignore_errors=True)
    (MEMORIA / "in_corso").rename(via)
    shutil.rmtree(via, ignore_errors=True)


def salva_com_era() -> None:
    """Prima di cominciare: il collegamento, le versioni che ci sono e i file dei servizi, in una cartella che resta finché non c'è l'esito (C528)."""
    dove, tmp = MEMORIA / "in_corso", MEMORIA / "in_corso.nuovo"
    shutil.rmtree(tmp, ignore_errors=True)
    (tmp / "servizi").mkdir(parents=True)
    for f in _servizi():
        shutil.copy2(f, tmp / "servizi" / f.name)
    (tmp / "stato.json").write_text(json.dumps({"attuale": os.readlink(BASE / "attuale"), "versioni": _versioni()}), encoding="utf-8")
    os.sync()
    tmp.rename(dove)


def rimetti_com_era(esegui: Callable = comando) -> None:
    """Prima il collegamento, che non chiede spazio (C527); poi via le versioni nuove, o alla terza prova a vuoto l'installatore cancellerebbe quella in uso (C524); poi i file dei servizi cambiati."""
    dove = MEMORIA / "in_corso"
    era = _json(dove / "stato.json")
    if not era.get("attuale"):
        raise No(f"non so quale versione rimettere: {dove} è rovinata. Serve guardare la macchina")
    tmp = BASE / "attuale.rimesso"
    tmp.unlink(missing_ok=True)
    tmp.symlink_to(era["attuale"])
    os.replace(tmp, BASE / "attuale")
    for v in _versioni():
        if v not in era.get("versioni", []) and v != Path(era["attuale"]).name:
            shutil.rmtree(BASE / v, ignore_errors=True)
    for f in sorted((dove / "servizi").iterdir()):
        if not (SERVIZI / f.name).exists() or (SERVIZI / f.name).read_bytes() != f.read_bytes():
            scrivi(SERVIZI / f.name, f.read_bytes())
    esegui(["systemctl", "daemon-reload"])
    if not (BASE / "attuale" / "codice").is_dir():
        raise No("la versione di prima non c'è più sul disco: serve reinstallare a mano")
    finito()
    print("== rimessa la versione di prima")


# ---- il lavoro ----
def prova(esegui: Callable = comando, resta: Callable = lambda s: s) -> None:
    """A secco, con il conto vero del demo e gli stessi limiti del giro: nessun ordine."""
    inizio = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())
    codice, _ = esegui(["systemctl", "start", PROVA], resta(600))
    _, registro = esegui(["journalctl", "-u", PROVA, "--since", f"{inizio} UTC", "-n", "40", "--no-pager", "-o", "cat"])
    print(registro.strip()[-2500:])
    if codice or "PROVA, TUTTO A POSTO" not in registro:
        raise No("la prova del secondo demo non finisce con «PROVA, TUTTO A POSTO»")


def pulisci(radice: Path, esegui: Callable = comando) -> None:
    """I resti di un'installazione interrotta."""
    for x in CARTELLA_LAVORO.glob(f"{PREFISSO}*"):
        shutil.rmtree(x, ignore_errors=True)
    esegui([*_git(radice), "worktree", "prune"])


def installa(o: dict, radice: Path = RADICE, esegui: Callable = comando) -> None:
    fine = time.monotonic() + TEMPO_S
    resta = lambda s: max(1.0, min(s, fine - time.monotonic()))  # noqa: E731
    albero = Path(tempfile.mkdtemp(prefix=PREFISSO, dir=CARTELLA_LAVORO)) / "versione"
    try:
        # solo la cartella delle azioni, alla versione dell'ordine: il repository intero pesa un gigabyte
        for cmd in ([*_git(radice), "worktree", "add", "--detach", "--no-checkout", str(albero), o["commit"]], [*_git(albero), "checkout", o["commit"], "--", "stock"]):
            codice, testo = esegui(cmd, resta(200))
            if codice:
                raise No(f"non riesco a preparare la versione: {testo.strip()[-300:]}")
        if Path(os.readlink(BASE / "attuale")).name not in _versioni()[-2:]:
            raise No("in uso non c'è una delle ultime due versioni: l'installatore la cancellerebbe e non si potrebbe tornare indietro. Serve reinstallare a mano")
        salva_com_era()
        try:
            codice, testo = esegui(["bash", str(albero / INSTALLATORE)], resta(500), albero)
            print(f"== {INSTALLATORE}: codice {codice}\n{testo.strip()[-1500:]}")
            if codice:
                raise No("l'installatore si è fermato")
            prova(esegui, resta)
        except BaseException:
            rimetti_com_era(esegui)
            raise
        finito()
    finally:
        pulisci(radice, esegui)


def principale(adesso: Optional[datetime] = None, esegui: Callable = comando) -> int:
    adesso = adesso or datetime.now(timezone.utc)
    try:
        if os.geteuid() != 0 or not CHIAVI[1].exists() or not BASE.is_dir():
            raise No("questa non è la macchina delle azioni, o il secondo demo non è mai stato installato a mano la prima volta")
        if (MEMORIA / "in_corso").is_dir():
            print("L'installazione di prima si è interrotta a metà")
            rimetti_com_era(esegui)
        pulisci(RADICE, esegui)
        o = leggi_ordine(ORDINE, adesso)
        controlla_versione(o, RADICE, esegui)
        solo_conti_demo()
        if in_uso(o["commit"]):
            print(f"GIÀ INSTALLATA il {_json(MEMORIA / 'azioni.json').get('quando')}: niente da fare")
            return 0
        non_adesso(adesso)
        print(f"Versione {o['commit'][:12]} per il secondo demo: {o['cosa']}\nOrdinata da {o['ordinata_da']}, rapporto {o['revisione']}")
        MEMORIA.mkdir(parents=True, exist_ok=True)
        installa(o, RADICE, esegui)
    except No as exc:
        print(f"NON INSTALLATA: {exc}")
        return exc.codice
    scrivi(MEMORIA / "azioni.json", json.dumps({"commit": o["commit"], "quando": adesso.strftime("%Y-%m-%dT%H:%M:%SZ")}).encode())
    _, timer = esegui(["systemctl", "list-timers", "trading-stock.timer", "trading-stock-demo2.timer", "--no-pager"])
    print(f"{timer.strip()}\nINSTALLATA la versione {o['commit'][:12]}")
    return 0


if __name__ == "__main__":
    sys.exit(principale())
