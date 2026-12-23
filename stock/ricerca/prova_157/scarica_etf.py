"""Prova 157: Yahoo di IJH e IJR (solo confronto con Alpaca su dividendi e chiusure), 2016-2024."""
from pathlib import Path

import pandas as pd
import yfinance as yf

from stock.ricerca import vault

for s in ("IJH", "IJR"):
    f = Path(__file__).resolve().parent / "dati" / f"yahoo_{s}.csv"
    if not f.exists():
        d = yf.Ticker(s).history(start="2016-01-01", end="2025-01-01", auto_adjust=False)
        d.index = pd.DatetimeIndex(d.index).tz_localize(None).normalize()
        vault.taglia(d).to_csv(f, index_label="data")
    print(s, len(pd.read_csv(f)))
