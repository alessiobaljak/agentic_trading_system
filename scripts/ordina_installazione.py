"""L'unico strumento dell'agente installatore (`.claude/agents/installer.md`): controlla l'ordine scritto dalla sessione principale, lo passa alla macchina e ne legge l'esito. Non sceglie cosa installare e non cambia l'ordine.

* `python3 -m scripts.ordina_installazione --controlla`   l'ordine è a posto? (non manda niente)
* `python3 -m scripts.ordina_installazione --esegui`      ricontrolla e manda la richiesta alla macchina
* `python3 -m scripts.ordina_installazione --esito`       aspetta fino a otto minuti la risposta e la mostra

L'ordine è `ops/installazioni/azioni.json`: `area`, `commit` (40 lettere e cifre), `parti` (oggi solo `["demo2"]`), `revisione` (il rapporto con l'APPROVE), `cosa`, `ordinata` (ora UTC), `ordinata_da`. Lo scrive solo la sessione principale di un'area."""
from __future__ import annotations

import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from scripts import installa_azioni as macchina

RADICE = Path(__file__).resolve().parents[1]
RICHIESTE, RISPOSTE = RADICE / "ops" / "requests", RADICE / "ops" / "results"
RAMO = "claude/brave-albattani-1b12fv"
VOCE = "installa-azioni"


def git(*a: str) -> str:
    r = subprocess.run(["git", *a], cwd=RADICE, capture_output=True, text=True, timeout=120)
    if r.returncode:
        raise macchina.No(f"git {a[0]}: {(r.stderr or r.stdout).strip()[-300:]}")
    return r.stdout


def _comando_qui(cmd: list, timeout: float = 120, cartella=None) -> tuple:
    r = subprocess.run(cmd, cwd=cartella, capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout


def controlla(adesso: datetime) -> dict:
    """Gli stessi controlli della macchina, più: l'ordine è salvato."""
    o = macchina.leggi_ordine(macchina.ORDINE, adesso)
    if git("status", "--porcelain", "--", str(macchina.ORDINE.relative_to(RADICE))).strip():
        raise macchina.No("l'ordine non è salvato nel ramo: lo salva la sessione principale")
    macchina.controlla_versione(o, RADICE, _comando_qui)
    return o


def ultima_richiesta() -> Path | None:
    f = sorted(RICHIESTE.glob(f"[0-9][0-9][0-9][0-9]-{VOCE}*.req"))
    return f[-1] if f else None


def solo_i_nostri() -> None:
    """Non si pubblicano per sbaglio altri salvataggi della sessione: fuori dal ramo ci può essere solo l'ordine (C530)."""
    git("fetch", "-q", "origin", RAMO)
    altri = [f for f in git("log", "--no-merges", "--name-only", "--format=", f"origin/{RAMO}..HEAD").split("\n") if f.strip() and not f.startswith(("ops/installazioni/", "ops/requests/"))]
    if altri:
        raise macchina.No(f"ci sono salvataggi della sessione non ancora pubblicati ({', '.join(sorted(set(altri))[:4])}): li pubblica la sessione principale, poi si riprova")


def manda(o: dict) -> Path:
    solo_i_nostri()
    n = max((int(m[1]) for f in RICHIESTE.glob("*.req") if (m := re.match(r"(\d{4})-", f.name))), default=0) + 1
    f = RICHIESTE / f"{n:04d}-{VOCE}-{o['commit'][:8]}.req"
    f.write_text(VOCE, encoding="utf-8")
    nome = str(f.relative_to(RADICE))
    git("add", nome)
    firma = git("log", "-1", "--format=%(trailers:only)", "--", str(macchina.ORDINE.relative_to(RADICE))).strip()       # la stessa del salvataggio dell'ordine
    git("commit", "-q", "-m", f"richiesta alla macchina: installazione delle azioni, versione {o['commit'][:8]} (ordine di {o['ordinata_da']})\n\n{firma}", "--", nome)
    for i in range(5):
        try:
            git("fetch", "-q", "origin", RAMO)
            try:
                git("merge", "-q", "--no-edit", f"origin/{RAMO}")
            except macchina.No as exc:
                subprocess.run(["git", "merge", "--abort"], cwd=RADICE, capture_output=True)      # la cartella della sessione resta com'era
                raise macchina.No(f"non riesco a unire il ramo, la richiesta è salvata ma non pubblicata: {exc}") from None
            git("push", "-q", "origin", f"HEAD:{RAMO}")
            return f
        except macchina.No:
            if i == 4:
                raise
            time.sleep(2 * (i + 1))
    return f


def esito(secondi: float = 480) -> int:
    f = ultima_richiesta()
    if f is None:
        print("nessuna richiesta d'installazione mandata")
        return 1
    fine = time.time() + secondi
    while True:
        git("fetch", "-q", "origin", RAMO)
        r = subprocess.run(["git", "show", f"FETCH_HEAD:ops/results/{f.stem}.md"], cwd=RADICE, capture_output=True, text=True)
        if r.returncode == 0:
            print(r.stdout[-6000:])
            return 0 if re.search(r"^(INSTALLATA|GIÀ INSTALLATA)", r.stdout, re.M) else 1
        if time.time() > fine:
            print(f"{f.name}: la macchina non ha ancora risposto")
            return 2
        time.sleep(10)


def main(argv: list) -> int:
    if len(argv) != 1 or argv[0] not in ("--controlla", "--esegui", "--esito"):
        print(__doc__)
        return 2
    try:
        if argv[0] == "--esito":
            return esito()
        o = controlla(datetime.now(timezone.utc))
        print(f"Ordine a posto: versione {o['commit'][:12]} per il secondo demo, {o['cosa']}\nOrdinata da {o['ordinata_da']} il {o['ordinata']}, rapporto {o['revisione']}")
        if argv[0] == "--esegui":
            print(f"mandata: {manda(o).name}")
        return 0
    except macchina.No as exc:
        print(f"NIENTE INSTALLAZIONE: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
