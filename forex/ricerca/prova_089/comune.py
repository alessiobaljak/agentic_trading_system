"""Griglia degli istanti, prezzi a un istante, minuti. Tutti i tempi sono minuti interi da 1970 in ora di Greenwich."""
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati

QUI = Path(__file__).resolve().parent
DOVE = QUI.parent / "dati" / "p089"
NY = "America/New_York"
BORSE = ["SPXUSD", "JPXJPY", "GRXEUR", "UKXGBP", "AUXAUD", "HKXHKD"]
MERCI = ["BCOUSD", "XAUUSD"]
GUIDE = BORSE + MERCI
PRIME = ["EUR", "GBP", "JPY", "CHF", "AUD", "NZD", "CAD", "SEK", "NOK", "SGD", "MXN", "ZAR"]
ALTRE_VALUTE = ["PLN", "HUF", "CZK", "DKK", "TRY", "HKD"]
VALUTE = PRIME + ALTRE_VALUTE
DOLLARO = len(VALUTE)                                   # indice della colonna sempre a zero
SETTE = ["EUR", "GBP", "JPY", "CHF", "AUD", "NZD", "CAD"]
PAIA = {v: (v + "USD" if v in ("EUR", "GBP", "AUD", "NZD") else "USD" + v) for v in VALUTE}
ANNI = range(2013, 2025)
NC = 44                                                 # 43 decisioni e la chiusura delle 15:40
K40 = 43


def minuti_int(indice) -> np.ndarray:
    return np.asarray(indice.as_unit("s").asi8 // 60, np.int64)


def da_locale(date: pd.DatetimeIndex, ore: float, fuso: str) -> np.ndarray:
    t = (date + pd.Timedelta(hours=ore)).tz_localize(fuso, ambiguous="NaT", nonexistent="NaT").tz_convert("UTC").tz_localize(None)
    return minuti_int(t)


def giorni_di_scambio() -> pd.DatetimeIndex:
    g = pd.bdate_range("2013-01-02", "2024-12-31")
    return g[~(((g.month == 12) & (g.day == 25)) | ((g.month == 1) & (g.day == 1)))]


def griglia(g: pd.DatetimeIndex) -> np.ndarray:
    inizio = da_locale(g - pd.Timedelta(days=1), 18 + 10 / 60, NY)
    return inizio[:, None] + 30 * np.arange(NC)[None, :]


def carica(nome: str):
    """(inizio del minuto, chiusura). Le guide da p089, le coppie dagli strumenti comuni."""
    if nome in GUIDE:
        f = sorted(DOVE.glob(f"{nome}_20*.parquet"))
        d = pd.concat([pd.read_parquet(x) for x in f]).sort_index()
        d = d[~d.index.duplicated() & (d.index < pd.Timestamp("2025-01-01"))]
    else:
        d = dati.minuti(nome, ANNI)
    assert d.index.max() < pd.Timestamp("2025-01-02")
    return minuti_int(d.index), d["c"].to_numpy(np.float64)


def prezzo(serie, t: np.ndarray, tol: int = 5) -> np.ndarray:
    """Ultimo minuto finito entro t (cominciato prima di t e non prima di t - tol)."""
    ini, c = serie
    i = np.searchsorted(ini, t, "left") - 1
    ok = (i >= 0) & (ini[np.maximum(i, 0)] >= t - tol)
    return np.where(ok, c[np.maximum(i, 0)], np.nan)
