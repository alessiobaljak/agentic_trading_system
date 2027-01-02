"""Il periodo chiuso del forex (forex/VAULT.md): le prove vedono solo i giorni fino al 31 dicembre 2024.

    from forex.ricerca.vault import taglia, controlla_serie
    controlla_serie(serie, prova=1)    # prima di salvare: errore se passa la data, salvo la prova aperta
"""
from __future__ import annotations
import json, re
from pathlib import Path
import pandas as pd

INIZIO, FINE_SVILUPPO = pd.Timestamp("2016-01-01"), pd.Timestamp("2024-12-31")
FINE_CHIUSO = pd.Timestamp("2026-10-30")      # l'ultimo giorno del periodo chiuso, scritto il 1° gennaio 2027 prima di ogni apertura: dopo, solo il paper
APERTURE = Path(__file__).with_name("aperture.json")
REGISTRO = Path(__file__).parents[1] / "REGISTRO.md"
DOMANDE = Path(__file__).parents[2] / "domande" / "forex.json"
STRUMENTI = Path(__file__).parents[1] / "revisioni" / "2027-01-01-strumenti-comuni.md"      # il revisore su prezzi, spese, interessi, esame e blocco


class PeriodoChiuso(Exception):
    pass


def _date(o) -> pd.DatetimeIndex:
    i = pd.DatetimeIndex(o.index if hasattr(o, "index") and not callable(o.index) else o)
    return i.tz_convert("UTC").tz_localize(None) if i.tz is not None else i


def taglia(o):
    """Tiene solo le righe fino al 31 dicembre 2024 compreso."""
    return o[_date(o).normalize() <= FINE_SVILUPPO]


def aperta(prova: int) -> bool:
    return APERTURE.exists() and str(int(prova)) in json.loads(APERTURE.read_text(encoding="utf-8"))


def controlla_serie(o, prova: int | None = None) -> None:
    d = _date(o)
    if len(d) and d.normalize().max() > FINE_SVILUPPO and not (prova is not None and aperta(prova)):
        raise PeriodoChiuso(f"la serie arriva a {d.max().date()}: il periodo chiuso comincia il 1° gennaio 2025 (forex/VAULT.md)")


def revisione_passata(testo: str) -> bool:
    """Vero solo se c'è una riga che dice esattamente «Verdetto: PASS» (con o senza asterischi) e nessun'altra riga di verdetto dice altro."""
    r = [re.sub(r"[*_#>`\s.]", "", x) for x in testo.splitlines() if re.match(r"[*_#>`\s]*verdetto\b", x, re.I)]
    return bool(r) and all(x.lower() == "verdetto:pass" for x in r)


def riga_registro(prova: int) -> str:
    righe = REGISTRO.read_text(encoding="utf-8").splitlines() if REGISTRO.exists() else []
    return next((r for r in righe if re.match(rf"\|\s*{int(prova)}\s*\|", r)), "")


def eccezione(prova: int, domanda: str | None) -> bool:
    """Un criterio dell'esame lo può togliere solo il proprietario, prova per prova: ci vogliono la sua risposta, con le sue parole, fra le `risposte` di
    `domande/forex.json` e «eccezione del proprietario» nella riga del registro (2 gennaio 2027). Il PASS del revisore serve lo stesso."""
    if not domanda or not DOMANDE.is_file(): return False
    r = [x for x in json.loads(DOMANDE.read_text(encoding="utf-8")).get("risposte", []) if x.get("id") == domanda and int(x.get("prova", -1)) == int(prova)]
    return bool(r and str(r[-1].get("risposta", "")).strip() and re.search(r"\beccezione del proprietario\b", riga_registro(prova), re.I))


def segna_apertura(prova: int, motivo: str, revisione: str, domanda: str | None = None) -> None:
    """Una volta sola per prova, dalla sessione principale: serve «esame intero: passa» nel registro (o l'eccezione del proprietario) e il PASS del revisore."""
    prova = int(prova)
    if not STRUMENTI.is_file() or not revisione_passata(STRUMENTI.read_text(encoding="utf-8")):
        raise PeriodoChiuso("il revisore non ha ancora dato PASS agli strumenti comuni (forex/revisioni/): nessuna prova si apre")
    if not re.search(r"\besame intero: passa\b", riga_registro(prova), re.I) and not eccezione(prova, domanda):
        raise PeriodoChiuso(f"nel registro la prova {prova} non ha «esame intero: passa»")
    f = Path(revisione)
    if not f.is_file() or not revisione_passata(f.read_text(encoding="utf-8")):
        raise PeriodoChiuso(f"la prova {prova} si apre solo con il PASS del revisore")
    d = json.loads(APERTURE.read_text(encoding="utf-8")) if APERTURE.exists() else {}
    if str(prova) in d: raise PeriodoChiuso(f"la prova {prova} è già stata aperta")
    d[str(prova)] = {"motivo": motivo, "revisione": str(revisione), "data": pd.Timestamp.now(tz="UTC").isoformat()} | ({"eccezione": domanda} if domanda else {})
    APERTURE.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def puo_entrare_nel_paper(prova: int) -> bool:
    """Regola di pietra: aperta, e nel registro sia l'esame sia il 2025-2026 passati."""
    r = riga_registro(prova); d = json.loads(APERTURE.read_text(encoding="utf-8")) if APERTURE.exists() else {}
    esame = re.search(r"\besame intero: passa\b", r, re.I) or eccezione(prova, d.get(str(int(prova)), {}).get("eccezione"))
    return bool(aperta(prova) and esame and re.search(r"\b2025-2026: passa\b", r, re.I))
