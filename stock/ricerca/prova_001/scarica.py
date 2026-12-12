"""Prova 1: scarica SPY e QQQ (yfinance, auto_adjust=False), taglia al 31 dicembre 2024, controlla, salva in stock/ricerca/dati/."""
from pathlib import Path
import yfinance as yf, pandas as pd
from stock.ricerca.vault import taglia, controlla_serie
DATI = Path(__file__).resolve().parents[1] / "dati"
DATI.mkdir(exist_ok=True)
for s in ("SPY", "QQQ"):
    d = yf.download(s, start="1993-01-01", end="2025-01-01", auto_adjust=False, progress=False, multi_level_index=False)
    d.index = pd.DatetimeIndex(d.index).tz_localize(None)
    d = taglia(d)
    controlla_serie(d, prova=1)
    d.to_csv(DATI / f"{s}.csv")
    print(s, len(d), d.index.min().date(), d.index.max().date())
