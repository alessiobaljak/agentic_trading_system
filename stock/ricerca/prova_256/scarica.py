"""Prova 256: scarico da Yahoo dei 13 fondi, con data di fine (nessun prezzo dopo il 31 dicembre 2024), in stock/ricerca/dati/p256/.
Lancio: python3 -m stock.ricerca.prova_256.scarica
Dei frazionamenti successivi al 2024 si legge solo il fatto societario (data e rapporto dell'ultimo), senza prezzi: serve a ricostruire il prezzo vero di allora."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import yfinance as yf

from stock.ricerca import vault

FONDI = ["SPY", "QQQ", "IWM", "DIA", "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
DATI = Path(__file__).resolve().parents[1] / "dati" / "p256"


def main() -> None:
    DATI.mkdir(parents=True, exist_ok=True)
    frazionamenti = {}
    for s in FONDI:
        d = yf.download(s, start="1999-01-04", end="2025-01-01", progress=False, auto_adjust=False, actions=True)
        if isinstance(d.columns, pd.MultiIndex):
            d.columns = d.columns.get_level_values(0)
        d = vault.taglia(d.rename(columns={"Adj Close": "AdjClose", "Stock Splits": "Split"}))
        d.to_csv(DATI / f"yahoo_{s}.csv")
        info = yf.Ticker(s).info
        quando, quanto = info.get("lastSplitDate"), info.get("lastSplitFactor")
        dopo = None
        if quando:
            g = datetime.fromtimestamp(quando, timezone.utc).date().isoformat()
            dopo = [g, quanto]
        dentro = {str(k.date()): float(v) for k, v in d["Split"].items() if v not in (0, 0.0) and v == v}
        frazionamenti[s] = {"nel_periodo": dentro, "ultimo_noto": dopo}
        print(s, len(d), d.index[0].date(), d.index[-1].date(), "frazionamenti", dentro, "ultimo", dopo,
              "chiusura fine 2024", round(float(d["Close"].iloc[-1]), 2))
    (DATI / "frazionamenti.json").write_text(json.dumps(frazionamenti, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
