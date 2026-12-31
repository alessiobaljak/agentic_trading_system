"""Prova 280: caricatori comuni. Niente dopo il 31/12/2024."""
import glob
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.serie_complete import pulito, barre

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
C = D / "p280"
QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_280")
FINE = pd.Timestamp("2024-12-31")


def yahoo(nome, col):
    s = pd.read_csv(D / nome, parse_dates=["Date"]).set_index("Date")
    return s[(s.index >= "2015-12-01") & (s.index <= FINE)]


def sedute():
    s = yahoo("SPY.csv", None)
    return pd.DatetimeIndex(s.index[s.index >= "2016-01-04"])


def campioni():
    return pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(C / "c_*.parquet")))], ignore_index=True)


def aggregati():
    return pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(C / "a_*.parquet")))], ignore_index=True)


def split():
    s = pd.read_parquet(D / "p253" / "frazionamenti.parquet"); s["g"] = pd.to_datetime(s.g)
    s["sim"] = s.sim.fillna("").map(pulito)
    return s[(s.molt > 0) & (s.molt != 1) & (s.g <= FINE)].drop_duplicates(["sim", "g", "molt"])
