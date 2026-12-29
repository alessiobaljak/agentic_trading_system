"""Prova 213: prezzi giornalieri Yahoo dei 29 fondi e dello SPY, fino al 31/12/2024, in ricerca/dati/p213/. Uso: python3 -m stock.ricerca.prova_213.scarica"""
from pathlib import Path
import pandas as pd
import yfinance as yf
from stock.ricerca import vault

D = Path(__file__).resolve().parent.parent / "dati" / "p213"
FONDI = "XLB XLE XLF XLI XLK XLP XLU XLV XLY IYR IYZ VNQ IBB XBI SOXX IGV IYT ITA IHI KBE KRE KIE XHB ITB XME XOP OIH XRT GDX".split()

if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True)
    for s in FONDI + ["SPY"]:
        f = D / f"yahoo_{s}.csv"
        if f.exists():
            continue
        d = yf.download(s, start="1993-01-01", end="2025-01-01", progress=False, auto_adjust=False, actions=True)
        if isinstance(d.columns, pd.MultiIndex):
            d.columns = d.columns.get_level_values(0)
        d = vault.taglia(d.rename(columns={"Adj Close": "AdjClose"}))
        d.to_csv(f)
    print(len(list(D.glob("yahoo_*.csv"))), "file")
