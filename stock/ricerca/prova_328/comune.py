"""Prova 328: percorsi e calendario. Niente dopo il 31/12/2024."""
from pathlib import Path
import pandas as pd

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_328")
DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
D = DATI / "p328"
FINE = pd.Timestamp("2024-12-31")
ANNI = range(2016, 2025)


def fondo(nome):
    f = {"SPY": ("SPY.csv", "Adj Close"), "IWM": ("yahoo_IWM.csv", "AdjClose")}[nome]
    d = pd.read_csv(DATI / f[0], parse_dates=["Date"]).set_index("Date")
    d = d[(d.index >= "2016-01-04") & (d.index <= FINE)]
    return pd.DataFrame({"c_r": d.Close, "c_a": d[f[1]]})


def sedute():
    return pd.DatetimeIndex(fondo("SPY").index)
