"""Le sorprese dei comunicati della Fed: la banca dati USMPD (U.S. Monetary Policy Event-Study Database) della Fed di San Francisco.

Fonte: https://www.frbsf.org/wp-content/uploads/USMPD.xlsx, gratuita, senza chiave (letta il 7 dicembre 2026: «Last update: 30 October
2026»). Si legge solo il foglio «Statements» (una riga per comunicato, dal 4 febbraio 1994) e solo quattro colonne: `Date` (il giorno del
comunicato), `date_time` (l'ora del comunicato, New York), `Unscheduled` (1: riunione straordinaria) e `MP1` (la variazione del tasso
atteso per la riunione dai future sui fondi federali, in punti percentuali, nella finestra da 10 minuti prima a 20 minuti dopo il
comunicato). Le righe dal 1° gennaio 2025 si tolgono appena lette (il periodo chiuso) e si contano. Serve alla idea I123 del banco di prova
(`stock/prove/banco/SCHEDA_I123.md`, `stock/prove/banco_lotto4b.py`). Il file sta fuori dal repository (`file_pubblici.py`).
"""
from __future__ import annotations

import io
from datetime import date

import pandas as pd

from stock.dati import file_pubblici

URL = "https://www.frbsf.org/wp-content/uploads/USMPD.xlsx"
FOGLIO = "Statements"
COLONNE = ("Date", "date_time", "Unscheduled", "MP1")
CHIUSO_DAL = date(2025, 1, 1)


def leggi(contenuto: bytes) -> tuple[pd.DataFrame, int]:
    """Il foglio «Statements»: una riga per comunicato con `giorno` (data), `ora` (Timestamp di New York, senza fuso; NaT se manca),
    `straordinaria` (bool) e `mp1` (float; NaN se manca), senza le righe dal 1° gennaio 2025 (contate)."""
    d = pd.read_excel(io.BytesIO(contenuto), sheet_name=FOGLIO)
    mancano = [c for c in COLONNE if c not in d.columns]
    if mancano:
        raise ValueError(f"USMPD: il foglio {FOGLIO} non ha le colonne {mancano} (colonne: {list(d.columns)[:12]})")
    giorno = pd.to_datetime(d["Date"], errors="coerce")
    t = pd.DataFrame({"giorno": giorno.dt.date, "ora": pd.to_datetime(d["date_time"], errors="coerce"),
                      "straordinaria": pd.to_numeric(d["Unscheduled"], errors="coerce").fillna(0).astype(int) != 0,
                      "mp1": pd.to_numeric(d["MP1"], errors="coerce").astype(float)})
    t = t[giorno.notna().to_numpy()]
    dentro = (t["giorno"] < CHIUSO_DAL).to_numpy()
    return t[dentro].sort_values("giorno", kind="stable").reset_index(drop=True), int((~dentro).sum())


def comunicati() -> tuple[pd.DataFrame, int]:
    """Il foglio «Statements» della banca dati (scaricata una volta, fuori dal repository), senza il periodo chiuso."""
    try:
        return file_pubblici.scarica_e_leggi(URL, "fed", "USMPD.xlsx", leggi)
    except (ValueError, KeyError) as e:
        raise SystemExit(f"sorprese della Fed: il file USMPD non si legge ({type(e).__name__}: {str(e)[:150]}). Il calcolo non va "
                         "avanti senza: rilanciare il lavoro (il file non letto non resta nella cache).") from e
