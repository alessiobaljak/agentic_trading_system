"""Il periodo chiuso delle azioni (stock/VAULT.md): le prove vedono solo i giorni fino al 31 dicembre 2024.

Uso nelle prove:
    from stock.ricerca.vault import taglia, controlla_serie
    prezzi = taglia(prezzi)            # toglie ogni riga dopo il 31 dicembre 2024
    controlla_serie(serie, prova=1)    # prima di salvare: errore se passa la data, salvo la prova aperta
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

FINE_SVILUPPO = pd.Timestamp("2024-12-31")
APERTURE = Path(__file__).with_name("aperture.json")


class PeriodoChiuso(Exception):
    pass


def _date(oggetto) -> pd.DatetimeIndex:
    idx = oggetto.index if hasattr(oggetto, "index") else oggetto
    idx = pd.DatetimeIndex(idx)
    return idx.tz_localize(None) if idx.tz is not None else idx


def taglia(oggetto):
    """Tiene solo le righe fino al 31 dicembre 2024 compreso (indice di date)."""
    return oggetto[_date(oggetto).normalize() <= FINE_SVILUPPO]


def aperta(prova: int) -> bool:
    if not APERTURE.exists():
        return False
    return str(prova) in json.loads(APERTURE.read_text(encoding="utf-8"))


def controlla_serie(oggetto, prova: int | None = None) -> None:
    """Errore se la serie contiene giorni del periodo chiuso e la prova non è stata aperta."""
    date = _date(oggetto)
    if len(date) and date.normalize().max() > FINE_SVILUPPO and not (prova is not None and aperta(prova)):
        raise PeriodoChiuso(f"la serie arriva a {date.max().date()}: il periodo chiuso comincia il 1° gennaio 2025 (stock/VAULT.md)")


PRIMA_CON_PROVA_DEL_REVISORE = 159        # dal 23 dicembre 2026 (stock/VAULT.md): prima si apriva anche senza


def revisione_passata(testo: str) -> bool:
    """Vero solo se una riga di verdetto dice PASS e nessuna riga di verdetto dice FAIL o INCONCLUSIVE (revisione della 183: prima bastava la parola ovunque nel file)."""
    righe = [r for r in testo.splitlines() if re.search(r"\bverdetto\b", r, re.I) and re.search(r"\b(PASS|FAIL|INCONCLUSIVE)\b", r)]
    return bool(righe) and all(re.search(r"\bPASS\b", r) and not re.search(r"\b(FAIL|INCONCLUSIVE)\b", r) for r in righe)


REGISTRO = Path(__file__).parents[1] / "REGISTRO.md"
PRIMA_CON_LETTURA = 210                   # dal 28 dicembre 2026: serve anche che la prova abbia passato la sua lettura


def lettura_fallita(prova: int) -> bool:
    """Vero se la riga della prova nel registro dice «non passa» (revisione della 210: il PASS del revisore dice che i numeri sono veri, non che la prova ha passato la sua lettura)."""
    righe = [r for r in REGISTRO.read_text(encoding="utf-8").splitlines() if r.startswith(f"| {prova} |")] if REGISTRO.exists() else []
    return any(re.search(r"\bnon passa\b", r, re.I) for r in righe)


PRIMA_CON_ESAME = 212                     # dal 29 dicembre 2026: anche l'esame intero della sezione 4 di REGOLE_COMUNI.md (probabilità 0,80, al massimo un anno in perdita, t robusto 3)


def esame_passato(prova: int) -> bool:
    """Vero solo se la riga della prova nel registro scrive «esame intero: passa»."""
    righe = [r for r in REGISTRO.read_text(encoding="utf-8").splitlines() if r.startswith(f"| {prova} |")] if REGISTRO.exists() else []
    return any(re.search(r"\besame intero: passa\b", r, re.I) for r in righe)


def segna_apertura(prova: int, motivo: str, revisione: str | None = None, decisione: str | None = None) -> None:
    """Una volta sola per prova, dalla sessione principale. Dalla 159 serve il rapporto del revisore (`revisione`: percorso del file, con
    il verdetto PASS) oppure le parole del proprietario (`decisione`)."""
    if prova >= PRIMA_CON_PROVA_DEL_REVISORE:
        letto = Path(revisione).read_text(encoding="utf-8") if revisione and Path(revisione).exists() else ""
        if not revisione_passata(letto) and not (decisione or "").strip():
            raise PeriodoChiuso(f"la prova {prova} si apre solo con il PASS del revisore o con una decisione del proprietario (stock/VAULT.md)")
        if prova >= PRIMA_CON_LETTURA and lettura_fallita(prova) and not (decisione or "").strip():
            raise PeriodoChiuso(f"la prova {prova} non passa la sua lettura (stock/REGISTRO.md): il PASS del revisore vale solo sui numeri")
        if prova >= PRIMA_CON_ESAME and not esame_passato(prova) and not (decisione or "").strip():
            raise PeriodoChiuso(f"nel registro la prova {prova} non ha «esame intero: passa» (REGOLE_COMUNI.md, sezione 4): al massimo un anno in perdita, t robusto da 3, probabilità 0,80")
    dati = json.loads(APERTURE.read_text(encoding="utf-8")) if APERTURE.exists() else {}
    if str(prova) in dati:
        raise PeriodoChiuso(f"la prova {prova} è già stata aperta")
    dati[str(prova)] = {"motivo": motivo, "data": pd.Timestamp.now(tz="UTC").isoformat(),
                        **{k: v for k, v in (("revisione", revisione), ("decisione", decisione)) if v}}
    APERTURE.write_text(json.dumps(dati, indent=1, ensure_ascii=False), encoding="utf-8")
