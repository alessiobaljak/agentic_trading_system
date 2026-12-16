"""Prova 82: scarica i 9 fondi settoriali da Yahoo (agente «Mozilla/5.0», UNA richiesta ciascuno, curl), 2005-2024; nessun dato dal 1/1/2025.
    python3 -m stock.ricerca.prova_082.scarica
period1 = 1/1/2005, period2 = 1/1/2025 00:00 UTC (c'e' il 31/12/2024); vault.taglia toglie comunque ogni giorno dopo. Nessun rendimento calcolato."""
from __future__ import annotations
import json
import subprocess
from pathlib import Path
import pandas as pd
from stock.ricerca import vault

D = Path(__file__).resolve().parent.parent / "dati" / "p82"
SIMBOLI = ["XLE", "KBE", "IYR", "IYT", "XRT", "XME", "XLP", "XLU", "XLV"]
URL = "https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1=1104537600&period2=1735689600&interval=1d"


def principale() -> None:
    D.mkdir(parents=True, exist_ok=True)
    for s in SIMBOLI:
        fj, fc = D / f"yahoo_{s}.json", D / f"yahoo_{s}.csv"
        if not fj.exists():
            subprocess.run(["curl", "-s", "-m", "90", "--fail", "-A", "Mozilla/5.0", "-o", str(fj), URL.format(s=s)], check=True)
        j = json.loads(fj.read_text())["chart"]["result"][0]
        q = j["indicators"]["quote"][0]
        off = j["meta"].get("gmtoffset", -18000)
        idx = pd.to_datetime(pd.Series(j["timestamp"]) + off, unit="s").dt.normalize()
        d = pd.DataFrame({"Date": idx, "Open": q["open"], "Close": q["close"], "AdjClose": j["indicators"]["adjclose"][0]["adjclose"]})
        d = d.dropna(subset=["Close"]).drop_duplicates("Date").set_index("Date")
        d = vault.taglia(d)
        vault.controlla_serie(d, prova=82)
        d.to_csv(fc)
        print(s, len(d), d.index.min().date(), d.index.max().date())


if __name__ == "__main__":
    principale()
