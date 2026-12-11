"""Il periodo chiuso delle azioni (`stock/VAULT.md`; regole comuni, punto 4.3; decisioni del proprietario del 24 ottobre e dell'11 dicembre 2026).

* **Periodo di sviluppo**: fino al 31 dicembre 2024 compreso. Qui si scrivono, si calcolano e si giudicano le prove.
* **Periodo chiuso**: dal 2 gennaio 2025 (primo giorno di borsa) al 30 settembre 2026. Ogni idea che ha passato l'esame sul periodo di
  sviluppo lo apre **una volta sola** per sé (`segna_apertura`), con lo stesso codice, prima della revisione e del demo.
* **Giorni in avanti**: dal 1° ottobre 2026. Non sono un periodo chiuso: sono la misura in avanti a tavolino (misura 75) e il demo.

Uso nelle prove:
    from stock import vault
    df = vault.taglia(df)                     # toglie le righe del periodo chiuso (indice di date)
    vault.controlla_serie(serie)              # prima di salvare: solleva PeriodoChiuso se c'è un giorno del periodo chiuso
La sola apertura ammessa: `vault.deve_essere_aperto(prova)` prima di leggere i dati chiusi; rifiuta se l'apertura di quella prova non è
scritta in `stock/vault/aperture.json` (la scrive solo la sessione principale delle azioni).
"""
from __future__ import annotations

import json
from datetime import date, datetime, timezone
from pathlib import Path

import pandas as pd

RADICE = Path(__file__).resolve().parents[1]
FINE_SVILUPPO = date(2024, 12, 31)
INIZIO_CHIUSO = date(2025, 1, 1)
FINE_CHIUSO = date(2026, 9, 30)
APERTURE = RADICE / "stock" / "vault" / "aperture.json"


class PeriodoChiuso(RuntimeError):
    """Una prova ha toccato il periodo chiuso senza un'apertura scritta."""


def _date(idx) -> pd.DatetimeIndex:
    d = pd.DatetimeIndex(pd.to_datetime(idx))
    return d.tz_convert("America/New_York").tz_localize(None) if d.tz is not None else d


def taglia(df):
    """La tabella o la serie senza le righe dopo il 31 dicembre 2024 (ora di New York se l'indice ha il fuso)."""
    if len(df) == 0:
        return df
    return df[_date(df.index) < pd.Timestamp(INIZIO_CHIUSO)]


def controlla_serie(serie) -> None:
    """Solleva `PeriodoChiuso` se la serie ha un giorno dopo il 31 dicembre 2024 (nel periodo chiuso o nei giorni in avanti)."""
    if len(serie) == 0:
        return
    ultimo = _date(serie.index).max()
    if ultimo >= pd.Timestamp(INIZIO_CHIUSO):
        raise PeriodoChiuso(f"la serie arriva al {ultimo.date()}, oltre il {FINE_SVILUPPO} (periodo chiuso, stock/VAULT.md)")


def aperture() -> dict:
    try:
        return json.loads(APERTURE.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def segna_apertura(prova: str, motivo: str, percorso: Path | None = None) -> dict:
    """Solo la sessione principale: scrive l'apertura del periodo chiuso per `prova` (una volta sola). Rifiuta se c'è già."""
    p = percorso or APERTURE
    try:
        a = json.loads(p.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        a = {}
    k = str(prova)
    if k in a:
        raise PeriodoChiuso(f"il periodo chiuso è già stato aperto per la prova {prova}: {a[k]}")
    a[k] = {"aperto": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), "motivo": motivo}
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(a, ensure_ascii=False, indent=1) + "\n")
    return a[k]


def deve_essere_aperto(prova: str, percorso: Path | None = None) -> None:
    p = percorso or APERTURE
    try:
        a = json.loads(p.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        a = {}
    if str(prova) not in a:
        raise PeriodoChiuso(f"la prova {prova} non ha un'apertura scritta in {p}")
