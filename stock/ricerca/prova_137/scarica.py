"""Prova 137: scarica IAU (Yahoo) e DTB3 dal 2004 in dati/. GLD, SPY e le barre Alpaca sono già nella cartella comune (sola lettura).
Niente dopo il 31/12/2024. Lancio: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_137.scarica"""
from pathlib import Path
import io
import pandas as pd
import requests
import yfinance as yf

from stock.ricerca import vault

DATI = Path(__file__).parent / "dati"


def main():
    DATI.mkdir(exist_ok=True)
    f = DATI / "yahoo_IAU.csv"
    if not f.exists():
        d = yf.download("IAU", start="2004-01-01", end="2025-01-01", progress=False, auto_adjust=False)
        if isinstance(d.columns, pd.MultiIndex):
            d.columns = d.columns.get_level_values(0)
        d = vault.taglia(d.rename(columns={"Adj Close": "AdjClose"}))
        d.to_csv(f)
    f = DATI / "fred_DTB3.csv"
    if not f.exists():
        r = requests.get("https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3&cosd=2004-01-01&coed=2024-12-31",
                         timeout=60, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        d = pd.read_csv(io.StringIO(r.text))
        d.columns = ["data", "tasso"]
        d[d["data"] <= "2024-12-31"].to_csv(f, index=False)


if __name__ == "__main__":
    main()
