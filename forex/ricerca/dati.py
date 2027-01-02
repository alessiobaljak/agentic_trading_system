"""I prezzi per le prove: solo 2016-2024, salvo prova aperta. Ora di Greenwich senza fuso. Il prezzo è quello di VENDITA (spese.py).

  minuti(coppia, anni=None, prova=None)     candele a un minuto: o h l c; l'indice è l'INIZIO del minuto
  candele(coppia, "h", prova=None)          candele più lunghe, indice = inizio; una candela si conosce solo alla sua fine
  giorni(coppia, prova=None)                giorno di scambio dalle 17:00 alle 17:00 di New York, data = giorno in cui finisce, lun-ven
  in_dollari(valuta, prova=None)            quanto vale in dollari un'unità della valuta, ogni giorno (chiusura)
  calendario()                              i giorni di scambio comuni (lun-ven, senza Natale e Capodanno) per la serie dell'esame

Dalla prova 69 le ore che mancavano nel 2023 sono riempite con una seconda fonte sulle 28 coppie principali e incroci (`seconda_fonte.py`). Le prove fino alla 68
si rifanno identiche con la variabile d'ambiente FOREX_PREZZI=prima."""
from __future__ import annotations
import os
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca.coppie import TUTTE
from forex.ricerca.vault import FINE_CHIUSO, FINE_SVILUPPO, PeriodoChiuso, aperta, taglia

DATI = Path(__file__).with_name("dati")
AGG = {"o": "first", "h": "max", "l": "min", "c": "last"}
SALTO = 0.02      # un minuto che si stacca più di così dalla mediana dei vicini e torna indietro è un prezzo sbagliato


def pulisci(d: pd.DataFrame) -> pd.DataFrame:
    """Via i doppioni, il fine settimana (venerdì 17:00 - domenica 17:00 di New York) e i prezzi sbagliati isolati (usa i 5 minuti prima e dopo)."""
    d = d[~d.index.duplicated()].sort_index()
    ny = d.index.tz_localize("UTC").tz_convert("America/New_York"); g, h = ny.dayofweek, ny.hour
    d = d[~((g == 5) | ((g == 4) & (h >= 17)) | ((g == 6) & (h < 17)))].astype(float)
    m = d["c"].rolling(11, center=True, min_periods=3).median()
    return d[((d.div(m, axis=0) - 1).abs() < SALTO).all(axis=1) | m.isna()]


def minuti(coppia: str, anni=None, prova: int | None = None) -> pd.DataFrame:
    """I minuti ripuliti. Il prezzo è quello di vendita da giugno 2009; prima è quello di acquisto (revisore, 1° gennaio 2027): attenti a protezioni e ordini a limite."""
    anni = list(anni or range(2016, 2025)); libera = prova is not None and aperta(prova)
    if max(anni) > FINE_SVILUPPO.year and not libera: raise PeriodoChiuso("il 2025-2026 è chiuso (forex/VAULT.md)")
    pezzi = [pd.read_parquet(f) for a in anni for f in sorted((DATI / ("chiuso" if a > 2024 else "minuti")).glob(f"{coppia}_{a}*.parquet"))]
    if not pezzi: raise FileNotFoundError(f"{coppia} {anni}: python3 -m forex.ricerca.scarica minuti")
    if 2023 in anni and os.environ.get("FOREX_PREZZI") != "prima" and (r := DATI / "riempiti" / f"{coppia}_2023.parquet").exists(): pezzi.append(pd.read_parquet(r))
    d = pulisci(pd.concat(pezzi)); return d[d.index < FINE_CHIUSO + pd.Timedelta(days=1)] if libera else taglia(d)


def candele(coppia: str, passo: str = "h", anni=None, prova: int | None = None) -> pd.DataFrame:
    return minuti(coppia, anni, prova).resample(passo).agg(AGG).dropna()


@lru_cache(256)
def _giorni(coppia: str, prova: int | None) -> pd.DataFrame:
    d = minuti(coppia, range(2016, 2027) if prova is not None and aperta(prova) else None, prova)
    g = (d.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    out = d.groupby(g).agg(AGG); out["minuti"] = d.groupby(g).size()
    return out[(out.index.dayofweek < 5) & (out["minuti"] >= 60)].rename_axis("giorno")


def giorni(coppia: str, prova: int | None = None) -> pd.DataFrame:
    return _giorni(coppia, prova).copy()


def in_dollari(valuta: str, prova: int | None = None) -> pd.Series:
    if valuta == "USD": return pd.Series(1.0, index=calendario(prova=prova))
    if valuta + "USD" in TUTTE: return giorni(valuta + "USD", prova)["c"]
    return 1 / giorni("USD" + valuta, prova)["c"]


def calendario(fine: str = "2024-12-31", prova: int | None = None) -> pd.DatetimeIndex:
    """Con una prova aperta arriva alla fine del periodo chiuso (`vault.FINE_CHIUSO`)."""
    if prova is not None and aperta(prova): fine = FINE_CHIUSO
    g = pd.bdate_range("2016-01-01", fine)
    return g[~(((g.month == 12) & (g.day == 25)) | ((g.month == 1) & (g.day == 1)))]


def guadagno(coppia: str, entrata, uscita, lato: int, cambio_entrata=1.0, cambio_uscita=1.0):
    """Guadagno in frazione del valore in dollari della posizione. cambio_* = dollari per unità della seconda valuta all'entrata e all'uscita (1 se è il dollaro)."""
    return lato * (np.asarray(uscita) / np.asarray(entrata) - 1) * np.asarray(cambio_uscita) / np.asarray(cambio_entrata)
