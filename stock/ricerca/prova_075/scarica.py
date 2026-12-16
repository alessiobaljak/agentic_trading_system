"""Prova 75: scarica FRED (DFF, DTB3, DGS10) e Yahoo (IEF) con curl, 2006-2024 (nessun dato dal 1/1/2025). Nessun rendimento calcolato.
    python3 -m stock.ricerca.prova_075.scarica
Yahoo: period2 = 1735689600 (1/1/2025 00:00 UTC) cosi' c'e' anche il 31/12/2024; vault.taglia toglie comunque ogni giorno dopo."""
from __future__ import annotations
import json
import subprocess
from pathlib import Path
import pandas as pd
from stock.ricerca import vault

D = Path(__file__).resolve().parent.parent / "dati" / "p75"
FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&cosd=2006-01-01&coed=2024-12-31"
YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/IEF?period1=1136073600&period2=1735689600&interval=1d"


def curl(url: str, dest: Path, agente: str | None = None) -> None:
    cmd = ["curl", "-s", "-m", "90", "--fail", "-o", str(dest)] + (["-A", agente] if agente else []) + [url]
    subprocess.run(cmd, check=True)


def principale() -> None:
    D.mkdir(parents=True, exist_ok=True)
    for s in ("DFF", "DTB3", "DGS10"):
        f = D / f"fred_{s}.csv"
        if not f.exists():
            curl(FRED.format(s=s), f)
        d = pd.read_csv(f)
        d.columns = ["data", "valore"]
        d = vault.taglia(d.set_index(pd.to_datetime(d["data"])))
        print(s, len(d), d.index.min().date(), d.index.max().date())
    fj, fc = D / "yahoo_IEF.json", D / "yahoo_IEF.csv"
    if not fj.exists():
        curl(YAHOO, fj, "Mozilla/5.0")
    j = json.loads(fj.read_text())["chart"]["result"][0]
    q = j["indicators"]["quote"][0]
    off = j["meta"].get("gmtoffset", -18000)
    idx = pd.to_datetime(pd.Series(j["timestamp"]) + off, unit="s").dt.normalize()
    d = pd.DataFrame({"Date": idx, "Open": q["open"], "Close": q["close"], "AdjClose": j["indicators"]["adjclose"][0]["adjclose"]})
    d = d.dropna(subset=["Close"]).drop_duplicates("Date").set_index("Date")
    d = vault.taglia(d)
    d.to_csv(fc)
    print("IEF", len(d), d.index.min().date(), d.index.max().date())


if __name__ == "__main__":
    principale()
