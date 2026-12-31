"""Prova 266: scarica i 30 fondi e SSO da Yahoo (con data di fine), taglia al 31/12/2024 e salva in stock/ricerca/dati/p266/."""
from pathlib import Path
import time
import pandas as pd, yfinance as yf

DATI = Path(__file__).resolve().parents[1] / "dati" / "p266"
FONDI = "XLB XLE XLF XLI XLK XLP XLU XLV XLY SMH IBB XBI KBE KRE KIE XHB ITB XRT XME XOP OIH XES ITA IHI IYT IGV IYR IYZ PBJ PHO".split()

if __name__ == "__main__":
    DATI.mkdir(parents=True, exist_ok=True)
    for s in FONDI + ["SSO"]:
        f = DATI / f"{s}.csv"
        if f.exists():
            continue
        d = yf.download(s, start="2010-01-01", end="2025-01-01", auto_adjust=False, progress=False, multi_level_index=False)
        d.index = pd.DatetimeIndex(d.index).tz_localize(None)
        d = d[d.index <= "2024-12-31"]
        if len(d) == 0:
            print("VUOTO", s)
            continue
        d.to_csv(f)
        time.sleep(1)
    print("file:", len(list(DATI.glob("*.csv"))), "byte:", sum(p.stat().st_size for p in DATI.glob("*.csv")))
