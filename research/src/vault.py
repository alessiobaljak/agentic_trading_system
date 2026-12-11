"""Il periodo chiuso della ricerca (decisione del proprietario dell'11 dicembre 2026, `research/VAULT.md`).

Ogni prova dalla 184 in poi si calcola e si giudica solo sul **periodo di sviluppo** (fino al 31 dicembre 2024 compreso). Dal 1° gennaio
2025 i dati sono il **periodo chiuso**: nessuna prova li vede finché non ha passato l'esame e la revisione sul periodo di sviluppo; allora
la sessione principale lo apre **una volta sola** per quella prova (`segna_apertura`), con le regole già fissate, prima del paper.

Uso nelle prove:
    from research.src import vault
    pan = vault.pannello_sviluppo()          # il pannello giornaliero tagliato al 31 dicembre 2024
    ore = vault.ore_sviluppo("BTCUSDT")      # candele a 1 ora tagliate allo stesso giorno
    vault.controlla_serie(serie, "settimane") # prima di salvare: nessun dato del periodo chiuso
La sola apertura ammessa: `vault.pannello_aperto(prova)` e `vault.ore_aperte(prova, simbolo)`, che rifiutano se l'apertura di quella prova
non è scritta in `research/vault/aperture.json` (la scrive solo la sessione principale con `segna_apertura`).
"""
from __future__ import annotations

import json
from datetime import date, datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

RADICE = Path(__file__).resolve().parents[2]
FINE_SVILUPPO = date(2024, 12, 31)
GIORNO_FINE = (FINE_SVILUPPO - date(1970, 1, 1)).days          # 20088: ultimo giorno (dall'epoca) del periodo di sviluppo
ORA_FINE = (GIORNO_FINE + 1) * 24                               # prima ora del periodo chiuso
PRIMA_PROVA = 184                                               # le prove dalla 184 in poi seguono il periodo chiuso
APERTURE = RADICE / "research" / "vault" / "aperture.json"


class PeriodoChiuso(RuntimeError):
    """Una prova ha toccato il periodo chiuso senza un'apertura scritta."""


def _taglia(pan: dict, ultimo: int) -> dict:
    t0, T = int(pan["t0"]), int(pan["close"].shape[0])
    n = max(0, min(T, ultimo - t0 + 1))
    out = {}
    for k, v in pan.items():
        if isinstance(v, np.ndarray) and v.ndim >= 1 and v.shape[0] == T:
            out[k] = v[:n].copy()
        elif isinstance(v, (pd.DataFrame, pd.Series)) and len(v) == T:
            out[k] = v.iloc[:n].copy()
        else:
            out[k] = v
    out["fine_sviluppo"] = FINE_SVILUPPO.isoformat()
    return out


def pannello_sviluppo() -> dict:
    """Il pannello giornaliero (`seconda.pannello()`) senza i giorni del periodo chiuso."""
    from research.programma6 import seconda as sc
    return _taglia(sc.pannello(), GIORNO_FINE)


def ore_sviluppo(simbolo: str) -> pd.DataFrame:
    """Le candele a 1 ora (`esecuzione.ore_di`) senza le ore del periodo chiuso (indice = ora dall'epoca)."""
    from research.programma6 import esecuzione as ex
    o = ex.ore_di(simbolo)
    return o[o.index < ORA_FINE] if len(o) else o


def controlla_serie(serie, tipo: str = "giorni") -> None:
    """Solleva `PeriodoChiuso` se la serie (indice in giorni dall'epoca, o date) arriva nel periodo chiuso. Per «settimane» l'indice è il
    lunedì e conta l'ultimo giorno della settimana (lunedì + 6)."""
    idx = serie.index
    if len(idx) == 0:
        return
    if isinstance(idx, pd.DatetimeIndex):
        giorni = ((idx.tz_localize(None) if idx.tz is not None else idx) - pd.Timestamp("1970-01-01")).days
    else:
        giorni = np.asarray(idx, dtype=float)
    ultimo = float(np.nanmax(giorni)) + (6 if tipo == "settimane" else 0)
    if ultimo > GIORNO_FINE:
        raise PeriodoChiuso(f"la serie arriva al giorno {int(ultimo)}, oltre il {FINE_SVILUPPO} (periodo chiuso, research/VAULT.md)")


def aperture() -> dict:
    try:
        return json.loads(APERTURE.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def segna_apertura(prova: int, motivo: str) -> dict:
    """Solo la sessione principale: scrive l'apertura del periodo chiuso per `prova` (una volta sola). Rifiuta se c'è già."""
    a = aperture()
    k = str(int(prova))
    if k in a:
        raise PeriodoChiuso(f"il periodo chiuso è già stato aperto per la prova {prova}: {a[k]}")
    a[k] = {"aperto": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), "motivo": motivo}
    APERTURE.parent.mkdir(parents=True, exist_ok=True)
    APERTURE.write_text(json.dumps(a, ensure_ascii=False, indent=1) + "\n")
    return a[k]


def _deve_essere_aperto(prova: int) -> None:
    if str(int(prova)) not in aperture():
        raise PeriodoChiuso(f"la prova {prova} non ha un'apertura scritta in {APERTURE}")


def pannello_aperto(prova: int) -> dict:
    """Il pannello intero, solo per una prova con l'apertura scritta."""
    _deve_essere_aperto(prova)
    from research.programma6 import seconda as sc
    return sc.pannello()


def ore_aperte(prova: int, simbolo: str) -> pd.DataFrame:
    _deve_essere_aperto(prova)
    from research.programma6 import esecuzione as ex
    return ex.ore_di(simbolo)
