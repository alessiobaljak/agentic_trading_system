"""Pubblica la dashboard su Vercel a orari fissi, mai a ogni salvataggio (il proprietario, 2 gennaio 2027: «l'obiettivo è evitare che saturiamo Vercel»).

Il piano gratuito accetta 100 pubblicazioni ogni 24 ore e conta **anche quelle annullate** (https://vercel.com/docs/limits; «Canceled builds are counted as full deployments», pagina
Ignored Build Step). Tre sessioni e la macchina fanno 300-400 salvataggi al giorno sullo stesso ramo: il limite è scattato il 19, il 24 e il 30 dicembre 2026 e il 2 gennaio 2027.

Come funziona, su un ramo solo:
* in `dashboard/vercel.json` le pubblicazioni sono **spente** (`git.deploymentEnabled: false`): un salvataggio normale non arriva a Vercel;
* `.github/workflows/pubblica_dashboard.yml` lancia questo programma quando finiscono i test di un salvataggio (gli orari di GitHub da soli saltano: il 1° gennaio un lavoro «ogni due ore» è
  partito tre volte), e a mano per le urgenze. Da solo pubblica **al massimo ogni ``PAUSA_MIN`` minuti, fra le ``ORE`` UTC**; a mano subito. Se `dashboard/` è cambiata dall'ultima
  pubblicazione riuscita salva un commit con l'interruttore acceso, aspetta che Vercel lo prenda e ne salva subito un altro con l'interruttore spento;
* **tetto**: mai più di ``TETTO`` pubblicazioni di questo lavoro in 24 ore, urgenze comprese, e niente se in tutto sono già ``LIMITE``. Se Vercel rifiuta, ci riprova il giro dopo: la pubblicazione porta sempre online tutto quello rimasto fermo.

Uso (lo fa GitHub): python3 -m scripts.pubblica_dashboard [--da-solo] [--prova]   (--da-solo: rispetta pausa e ore, e con --prova dice solo se è ora; --prova non tocca niente)."""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

RADICE = Path(__file__).resolve().parents[1]
VERCEL = RADICE / "dashboard" / "vercel.json"
REPO, RAMO = "alessiobaljak/agentic_trading_system", "claude/brave-albattani-1b12fv"
TETTO, LIMITE, TITOLO = 20, 80, "dashboard: pubblicazione"
PAUSA_MIN, ORE = 115, range(5, 22)
FUORI = (":(exclude)dashboard/vercel.json", ":(exclude)dashboard/app/data/agenti.json")      # da soli non meritano una pubblicazione: l'elenco degli agenti la pagina lo completa da sé


def git(*a: str, ok: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *a], cwd=RADICE, capture_output=True, text=True, check=ok)


def api(percorso: str):
    r = urllib.request.Request(f"https://api.github.com/repos/{REPO}/{percorso}", headers={"Accept": "application/vnd.github+json"})
    if os.getenv("GH_TOKEN"):
        r.add_header("Authorization", f"Bearer {os.environ['GH_TOKEN']}")
    return json.load(urllib.request.urlopen(r, timeout=30))


def con_interruttore(testo: str, acceso: bool) -> str:
    """Il contenuto di `vercel.json` con le pubblicazioni accese o spente; il resto non cambia."""
    d = json.loads(testo)
    d.setdefault("git", {})["deploymentEnabled"] = acceso
    return json.dumps(d, indent=2, ensure_ascii=False) + "\n"


def nelle_ultime_24_ore(pubblicazioni: list, adesso: datetime) -> int:
    return sum(datetime.fromisoformat(p["created_at"].replace("Z", "+00:00")) > adesso - timedelta(hours=24) for p in pubblicazioni)


def di_questo_lavoro(pubblicazioni: list) -> list:
    return [p for p in pubblicazioni if git("log", "-1", "--format=%s", p["sha"], ok=False).stdout.startswith(TITOLO)]


def e_ora(pubblicazioni: list, adesso: datetime) -> str:
    """"" = da solo può pubblicare; altrimenti il motivo per cui aspetta (ore di notte, o pausa dall'ultima, riuscita o no)."""
    if adesso.hour not in ORE:
        return f"di notte no: si pubblica fra le {ORE[0]:02d}:00 e le {ORE[-1]:02d}:59 UTC"
    ultima = max((datetime.fromisoformat(p["created_at"].replace("Z", "+00:00")) for p in pubblicazioni), default=None)
    minuti = (adesso - ultima).total_seconds() / 60 if ultima else 1e9
    return "" if minuti >= PAUSA_MIN else f"l'ultima è di {minuti:.0f} minuti fa, se ne aspettano {PAUSA_MIN}"


def decidi(cambiata: bool, fatte: int, in_tutto: int = 0) -> str:
    """"" = si pubblica; altrimenti il motivo per cui no."""
    if not cambiata:
        return "la dashboard è uguale all'ultima pubblicazione riuscita"
    if in_tutto >= LIMITE:
        return f"già {in_tutto} pubblicazioni in tutto nelle ultime 24 ore, troppo vicino al limite di Vercel (100)"
    if fatte >= TETTO:
        return f"già {fatte} pubblicazioni nelle ultime 24 ore, il tetto è {TETTO}"
    return ""


def ultima_riuscita(pubblicazioni: list) -> str:
    for p in pubblicazioni[:30]:
        if any(s["state"] == "success" for s in api(f"deployments/{p['id']}/statuses?per_page=10")):
            return p["sha"]
    return ""


def cambiata(sha: str) -> bool:
    if not sha or git("cat-file", "-e", f"{sha}^{{commit}}", ok=False).returncode:
        return True
    return bool(git("diff", "--quiet", sha, "HEAD", "--", "dashboard", *FUORI, ok=False).returncode)


def salva(acceso: bool, titolo: str) -> str:
    """Un commit con l'interruttore, messo in cima al ramo anche se intanto qualcuno ha salvato. Restituisce il commit."""
    for prova in range(6):
        git("fetch", "-q", "origin", RAMO)
        git("reset", "-q", "--keep", "FETCH_HEAD")
        VERCEL.write_text(con_interruttore(VERCEL.read_text(encoding="utf-8"), acceso), encoding="utf-8")
        if acceso:
            subprocess.run(["python3", "dashboard/strumenti/agenti_dati.py"], cwd=RADICE, check=False)
        git("add", "dashboard/vercel.json", "dashboard/app/data/agenti.json")
        if not git("diff", "--cached", "--quiet", ok=False).returncode:
            return git("rev-parse", "HEAD").stdout.strip()
        git("commit", "-q", "-m", titolo + " [skip ci]")
        if not git("push", "-q", "origin", f"HEAD:{RAMO}", ok=False).returncode:
            return git("rev-parse", "HEAD").stdout.strip()
        time.sleep(2 + 3 * prova)
    raise SystemExit("non riesco a salvare sul ramo dopo 6 tentativi")


def esito(sha: str, attesa_s: int, finale: bool) -> tuple:
    """(stato, descrizione) di Vercel per quel commit: il primo che compare, o quello finale."""
    fine, x = time.time() + attesa_s, ("nessuno", "Vercel non ha risposto")
    while time.time() < fine:
        v = [s for s in api(f"commits/{sha}/status")["statuses"] if s["context"].startswith("Vercel")]
        if v:
            x = (v[0]["state"], v[0]["description"])
            if not finale or x[0] != "pending":
                return x
        time.sleep(8)
    return x


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--prova", action="store_true")
    p.add_argument("--da-solo", action="store_true")
    a = p.parse_args()
    tutte = api("deployments?environment=Production&per_page=100")
    if a.da_solo:
        aspetta = e_ora(tutte, datetime.now(timezone.utc))
        if os.getenv("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as h:
                h.write(f"ora={'no' if aspetta else 'si'}\n")
        if aspetta or a.prova:
            print(aspetta or "è ora")
            return 0
    sha = ultima_riuscita(tutte)
    adesso = datetime.now(timezone.utc)
    in_tutto = nelle_ultime_24_ore(tutte, adesso)
    fatte = nelle_ultime_24_ore(di_questo_lavoro(tutte[:in_tutto]), adesso)
    no = decidi(cambiata(sha), fatte, in_tutto)
    print(f"ultima pubblicazione riuscita {sha[:7] or 'non trovata'}; nelle ultime 24 ore {in_tutto}, di questo lavoro {fatte} (tetto {TETTO}); "
          f"{'non si pubblica: ' + no if no else 'si pubblica'}")
    if a.prova:
        return 0
    if no:
        if json.loads(VERCEL.read_text(encoding="utf-8")).get("git", {}).get("deploymentEnabled", True):      # rimasto acceso da un giro interrotto
            salva(False, "dashboard: interruttore di Vercel spento")
        return 0
    try:
        mio = salva(True, TITOLO)
        print("commit", mio[:7], *esito(mio, 120, False))
    finally:
        salva(False, "dashboard: interruttore di Vercel spento")
    print("esito", *esito(mio, 420, True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
