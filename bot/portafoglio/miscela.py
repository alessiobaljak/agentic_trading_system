"""La miscela F5 e G11 metà e metà per il conto vero: un file di decisione unico, composto dai file del paper (18 dicembre 2026).

Il proprietario, 18 dicembre 2026, alla domanda «Tieni F5 per gennaio, e intanto preparo il codice per F5 e G11 metà e metà?»: «F5 e
prepara la miscela» (`docs/decisioni_del_proprietario.md`). Il conto vero resta su F5 (`conto_vero.STRATEGIA`); questo modulo serve
solo quando `conto_vero.STRATEGIA` vale ``"F5+G11"``, un cambio che passa dalla revisione del codice degli ordini e dalla versione
approvata dal proprietario dalla dashboard.

La miscela è quella misurata come «F5+G11 come il bot» in `allocazione/CONFRONTO_GENNAIO_RISULTATI.md` (motore orario delle prove
257 e 258, 300%, stop del conto vero): ogni giorno alle 00:05 UTC i pesi voluti di ogni moneta sono

    0,5 × peso di F5 della sua settimana (il lunedì di quel giorno) + 0,5 × peso di G11 del giorno,

con la posizione netta per moneta, e il conto si riporta ogni giorno a quei pesi (la parte di F5 torna ogni giorno ai pesi del lunedì).
Sul 2021-2026 fa +124% l'anno, Sharpe 2,28, discesa oraria −42%, uno stop (F5 da sola +118%, 2,03, −44,7%, tre stop); le parti
tenute separate (quote riportate il lunedì, F5 che deriva nella settimana) +129% l'anno e 2,33 (backlog P48).

I due file sono quelli che il paper scrive già: `data/paper_f5.json` (il lunedì) e `data/paper_g11.json` (ogni giorno); di ognuno si
usano solo ``ultimo_lunedi`` (il giorno della decisione, giorni dall'epoca) e ``pesi`` (al 300%, i due lati da 1,5). Il file composto ha
gli stessi due campi, così il conto vero lo legge come legge quello di F5. **Una decisione nuova solo con le due parti giuste**: G11 del
giorno e F5 del lunedì di quel giorno; il lunedì si aspetta F5 nuova, e senza F5 della settimana (paper fermo) niente decisione nuova:
il file resta quello di ieri e il conto vero, oltre l'età massima della decisione, non manda ordini nuovi (l'allarme c'è già).
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path
from typing import Optional

STRATEGIA = "F5+G11"
QUOTE = {"F5": 0.5, "G11": 0.5}
PESO_TRASCURABILE = 1e-12          # un peso netto più piccolo di questo è zero (i due lati che si annullano)


def lunedi_di(giorno: int) -> int:
    """Il lunedì della settimana di ``giorno`` (giorni dall'epoca: il giorno 0 è giovedì 1° gennaio 1970, il 4 è un lunedì)."""
    return int(giorno) - ((int(giorno) + 3) % 7)


def _pesi_validi(pesi) -> Optional[dict]:
    """I pesi di un file del paper, se sono un dizionario di numeri finiti e non vuoto; altrimenti None."""
    if not isinstance(pesi, dict) or not pesi:
        return None
    out = {}
    for s, w in pesi.items():
        if not isinstance(s, str) or not s:
            return None
        try:
            v = float(w)
        except (TypeError, ValueError):
            return None
        if not math.isfinite(v):
            return None
        out[s] = v
    return out


def componi(f5: dict, g11: dict) -> Optional[dict]:
    """La decisione della miscela da quelle di F5 e di G11, o None se le due parti non sono quelle giuste per lo stesso giorno."""
    try:
        g = int((g11 or {}).get("ultimo_lunedi") or 0)
        m = int((f5 or {}).get("ultimo_lunedi") or 0)
    except (TypeError, ValueError):
        return None
    if g <= 0 or m <= 0 or m != lunedi_di(g):
        return None
    p5, p11 = _pesi_validi((f5 or {}).get("pesi")), _pesi_validi((g11 or {}).get("pesi"))
    if p5 is None or p11 is None:
        return None
    pesi = {}
    for s in sorted(set(p5) | set(p11)):
        w = QUOTE["F5"] * p5.get(s, 0.0) + QUOTE["G11"] * p11.get(s, 0.0)
        if abs(w) > PESO_TRASCURABILE:
            pesi[s] = w
    return {"ultimo_lunedi": g, "pesi": pesi, "strategia": STRATEGIA, "quote": dict(QUOTE),
            "decisioni": {"F5": m, "G11": g}}


def _leggi(f: Path) -> dict:
    try:
        d = json.loads(Path(f).read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001  (file assente, a metà o illeggibile: nessuna decisione nuova)
        return {}
    return d if isinstance(d, dict) else {}


def aggiorna(file_f5: Path, file_g11: Path, file_miscela: Path) -> Optional[dict]:
    """Scrive la decisione della miscela se c'è una decisione nuova (o diversa) da quella nel file; la restituisce, o None se le
    due parti non sono pronte (il file resta com'è). Scrittura atomica: chi legge vede il file vecchio o quello nuovo, mai metà."""
    nuova = componi(_leggi(file_f5), _leggi(file_g11))
    if nuova is None:
        return None
    vecchia = _leggi(file_miscela)
    if (int(vecchia.get("ultimo_lunedi") or 0) == nuova["ultimo_lunedi"] and vecchia.get("pesi") == nuova["pesi"]
            and vecchia.get("decisioni") == nuova["decisioni"]):
        return nuova
    file_miscela = Path(file_miscela)
    file_miscela.parent.mkdir(parents=True, exist_ok=True)
    tmp = file_miscela.with_name(file_miscela.name + ".tmp")
    tmp.write_text(json.dumps(nuova, sort_keys=True), encoding="utf-8")
    os.replace(tmp, file_miscela)
    return nuova
