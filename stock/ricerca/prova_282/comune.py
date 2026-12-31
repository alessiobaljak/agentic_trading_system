"""Prova 282: caricatori comuni. Niente dopo il 31/12/2024."""
from pathlib import Path
import numpy as np, pandas as pd

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_282")
DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
D = DATI / "p282"
FINE = pd.Timestamp("2024-12-31")


def spy():
    """SPY di Yahoo: apertura, chiusura, chiusura totale (dividendi), solo fino al 2024."""
    s = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    return s[(s.index >= "2016-01-04") & (s.index <= FINE)]


def sedute():
    return pd.DatetimeIndex(spy().index)
