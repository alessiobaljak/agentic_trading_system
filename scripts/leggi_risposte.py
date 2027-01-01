"""Le risposte del proprietario date dalla dashboard (il proprietario, 30 dicembre 2026: «non puoi fare in modo che le domande quando seleziono la risposta venga
salvata e tu la leggi da qualche parte senza che la copio?»).

La pagina «Domande» scrive su Firebase `/risposte/<area>/<id> = {scelta, ora}` (lo può fare solo lui: `firebase/database.rules.json`), anche una risposta scritta a mano (31 dicembre 2026). Il lavoro di GitHub
`snapshot.yml`, ogni due ore o a richiesta, lancia questo script e salva tutto in `domande/risposte.json`, che le sessioni leggono.

* `python3 -m scripts.leggi_risposte`           legge Firebase e scrive il file (solo su GitHub, dove c'è la chiave di lettura);
* `python3 -m scripts.leggi_risposte --nuove`   senza rete: le risposte ancora da mettere in pratica, anche a domande tolte o sostituite nel frattempo.

Prima di mettere in pratica una risposta si rilancia il lavoro e si rilegge: può averla cambiata. Una risposta vale per quello che la domanda chiede. Soldi veri, riavvii e spegnimenti si confermano sempre anche in chat (`domande/README.md`)."""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

CARTELLA = Path(__file__).resolve().parents[1] / "domande"
FILE = CARTELLA / "risposte.json"
AREE = ("crypto", "azioni", "forex")
PEZZI = 4                     # una risposta scritta a mano può occupare fino a quattro voci: <id>, <id>--2, <id>--3, <id>--4 (dashboard/app/lib/domande.ts)
_SEGRETO = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|(?=[A-Za-z0-9_+/=-]*\d)(?=[A-Za-z0-9_+/=-]*[A-Za-z])[A-Za-z0-9_+/=-]{24,}")


def _senza_segreti(testo: str) -> str:
    """Il file finisce in un repository pubblico: una chiave o un indirizzo scritti per sbaglio nel campo libero non ci devono arrivare."""
    return _SEGRETO.sub("[tolto]", testo)


def _per_area(grezze: object) -> object:
    """Le risposte del forex arrivano fra quelle delle crypto con `forex-` davanti (dashboard/app/lib/domande.ts): le regole di Firebase pubblicate conoscono solo crypto e azioni."""
    if not isinstance(grezze, dict) or not isinstance(grezze.get("crypto"), dict):
        return grezze
    mie = {str(k): v for k, v in grezze["crypto"].items()}
    return {**grezze, "crypto": {k: v for k, v in mie.items() if not k.startswith("forex-")}, "forex": {k[6:]: v for k, v in mie.items() if k.startswith("forex-")}}


def pulite(grezze: object) -> dict:
    """Solo quello che ha la forma giusta: area nota, identificativo semplice, una frase corta e un'ora."""
    grezze = _per_area(grezze)
    fuori: dict = {}
    for area in AREE:
        voci = grezze.get(area) if isinstance(grezze, dict) else None
        for chiave, v in sorted((voci or {}).items()) if isinstance(voci, dict) else []:
            if not re.fullmatch(r"[a-z0-9-]{1,40}", str(chiave)) or not isinstance(v, dict):
                continue
            scelta, ora = v.get("scelta"), v.get("ora")
            if not isinstance(scelta, str) or not 0 < len(scelta) <= 240 or not isinstance(ora, (int, float)) or isinstance(ora, bool):
                continue
            if re.search(r"--[2-9]$", str(chiave)):          # il seguito di una risposta lunga: si unisce alla sua prima voce
                continue
            for k in range(2, PEZZI + 1):
                seguito = voci.get(f"{chiave}--{k}")
                if not isinstance(seguito, dict) or not isinstance(seguito.get("scelta"), str) or len(seguito["scelta"]) > 240:
                    break
                scelta += seguito["scelta"]
            try:                                           # una risposta storta non ferma le altre (revisione del 30 dicembre 2026, C499)
                quando = datetime.fromtimestamp(ora / 1000, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                testo = _senza_segreti(" ".join(scelta.encode("utf-8", "ignore").decode("utf-8").split()))
            except (OverflowError, ValueError, OSError):
                continue
            fuori.setdefault(area, {})[chiave] = {"scelta": testo, "ora": quando}
    return fuori


# da quando ogni risposta messa in pratica porta l'`id` della domanda: prima non si può sapere quali sono già state lette
CON_ID_DAL = "2026-12-31T12:26"


def nuove(cartella: Path = CARTELLA) -> list[str]:
    """Le risposte ancora da mettere in pratica, una riga ciascuna: quelle a domande aperte, e quelle a domande tolte o sostituite prima che qualcuno le leggesse (31 dicembre 2026: una risposta del
    proprietario alla sessione stock è rimasta un'ora e mezza senza che nessuno la vedesse). Una risposta scritta a mano si segnala."""
    try:
        date = json.loads((cartella / "risposte.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    righe = []
    for area in AREE:
        if not (cartella / f"{area}.json").exists():        # un'area appena nata non ha ancora domande
            continue
        d = json.loads((cartella / f"{area}.json").read_text(encoding="utf-8"))
        aperte = d.get("domande", [])
        for x in aperte:
            r = date.get(area, {}).get(x["id"])
            if r and str(r["ora"])[:10] >= x["del"]:       # un identificativo riusato non prende la risposta di prima (C498)
                nota = "" if any(r["scelta"].startswith(o.strip()) for o in x["opzioni"]) else "  (scritta a mano: leggerla intera; se non è chiara, chiedere)"
                righe.append(f"[{area}] {x['id']}: {x['titolo']} -> «{r['scelta']}» ({r['ora']}){nota}")
        note = {x["id"] for x in aperte} | {x["id"] for x in d.get("risposte", []) if x.get("id")}
        for nome, r in date.get(area, {}).items():
            if nome not in note and str(r["ora"]) >= CON_ID_DAL:
                righe.append(f"[{area}] {nome}: domanda non più in elenco -> «{r['scelta']}» ({r['ora']})  (metterla in pratica e scriverla fra le `risposte` con il suo `id`)")
    return righe


def main() -> int:
    if "--nuove" in sys.argv:
        print("\n".join(nuove()) or "nessuna risposta nuova")
        return 0
    from bot.core.firebase_client import get_firebase
    # solo se Firebase ha risposto davvero si riscrive il file, anche vuoto: una risposta tolta non deve restare valida (C497)
    letto, grezze = get_firebase().leggi_rtdb_davvero("/risposte")
    if not letto:
        print("Firebase non ha risposto: il file resta com'è")
        return 0
    testo = json.dumps(pulite(grezze), ensure_ascii=False, indent=1) + "\n"
    if not FILE.exists() or FILE.read_text(encoding="utf-8") != testo:
        FILE.write_text(testo, encoding="utf-8")
        print("risposte salvate")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
