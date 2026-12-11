"""I volumi giornalieri e il settore delle aziende per la scheda I108 del banco di prova (`stock/prove/banco/SCHEDA_I108.md`).

* **I volumi**: le azioni scambiate ogni giorno (non rettificate) delle barre giornaliere di Alpaca con il simbolo di allora, già
  nell'archivio dei prezzi del banco (tipo `1Day_allora`, colonna `volume`, scaricate con i prezzi: `p027.scarica`), **fuori dal
  repository**. Il banco dà al segnale le barre senza il volume (`p003.prepara_titolo`): questo caricatore le rilegge. I giorni dal 1°
  gennaio 2025 si tolgono appena letti.
* **Il settore**: il codice SIC dell'elenco dei depositi della SEC già nel repository, `prove/dati/P031_redditivita.csv.gz` (prova 31) e
  `prove/dati/P034_comunicati.csv.gz` (prova 34), per codice SEC dell'azienda (CIK): lo stesso codice che darebbe `stock/dati/sedi.py`
  (l'elenco della SEC di oggi), **senza scaricare niente dalla SEC** (quindi senza il contatto della SEC). Controllato l'8 dicembre 2026:
  6.042 aziende con il codice; dei membri dell'S&P 500 con il codice SEC di allora, 482 su 483 a fine giugno 2016, 496 su 496 a fine 2019,
  498 su 498 a fine novembre 2024.

    from stock.dati import volumi
    volumi.volumi(["AAPL", "MMM"])        # giorni (data di New York) × simboli: azioni scambiate
    volumi.settori()                      # CIK → codice SIC
"""
from __future__ import annotations

from collections.abc import Callable, Iterable
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from stock.dati import archivio, controlli

FINO = date(2024, 12, 31)
TIPO = "1Day_allora"
DATI = Path(__file__).resolve().parents[1] / "prove" / "dati"


def volume_di(barre: pd.DataFrame | None) -> pd.Series:
    """Il volume giornaliero di un titolo (indice: la data di New York), fino al 31 dicembre 2024; vuoto senza la colonna."""
    if barre is None or barre.empty or "volume" not in barre:
        return pd.Series(dtype=float)
    giorni = controlli.date_ny(barre.index)
    s = pd.Series(barre["volume"].to_numpy(float), index=pd.Index(list(giorni), dtype=object))
    s = s[[g <= FINO for g in s.index]]
    return s[~s.index.duplicated(keep="last")]


def volumi(simboli: Iterable[str], cartella=None, leggi: Callable[[str], pd.DataFrame | None] | None = None) -> pd.DataFrame:
    """Giorni × simboli: le azioni scambiate (non rettificate), vuoto dove il simbolo non ha la barra. I simboli senza barre nell'archivio
    non hanno la colonna."""
    leggi = leggi or (lambda s: archivio.carica(s, TIPO, cartella))
    colonne = {}
    for s in sorted(set(simboli)):
        v = volume_di(leggi(s))
        if len(v):
            colonne[s] = v
    if not colonne:
        return pd.DataFrame()
    giorni = sorted(set().union(*[set(v.index) for v in colonne.values()]))
    idx = pd.Index(giorni, dtype=object)
    out = pd.DataFrame({s: v.reindex(idx) for s, v in colonne.items()}, index=idx, dtype=float)
    if len(out) and max(out.index) > FINO:
        raise SystemExit("volumi: un giorno del periodo chiuso è rimasto (non si usa)")
    return out


def settori() -> dict[int, int]:
    """CIK → codice SIC, dai due file della SEC già nel repository (prima la prova 31, poi la prova 34 per le aziende che non ci sono)."""
    out: dict[int, int] = {}
    r = pd.read_csv(DATI / "P031_redditivita.csv.gz", usecols=["cik", "sic"])
    k = pd.read_csv(DATI / "P034_comunicati.csv.gz", usecols=["cik", "sic"], dtype={"sic": str}, keep_default_na=False)
    for cik, sic in [*zip(r["cik"], r["sic"]), *zip(k["cik"], pd.to_numeric(k["sic"], errors="coerce"))]:
        if sic is not None and np.isfinite(float(sic)):
            out.setdefault(int(cik), int(float(sic)))
    return out
