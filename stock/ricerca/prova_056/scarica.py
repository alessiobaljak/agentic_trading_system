"""Prova 56: scarico dell'indice giornaliero dell'incertezza sulla politica economica (FRED USEPUINDXD, senza chiave) e del VIX.
Righe fino al 31/12/2024 (vault). Salva in stock/ricerca/dati/p56_fred_USEPUINDXD.csv e p56_yahoo_VIX.csv.
    python3 -m stock.ricerca.prova_056.scarica
Il VIX: lo scarico Yahoo e' tentato; se non risponde si usa il file ^VIX gia' scaricato dalla prova 34 (stesso dato, dichiarato in VERIFICA.md)."""
from __future__ import annotations

import io

import pandas as pd
import requests

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI

URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=USEPUINDXD&cosd=2013-01-01&coed=2024-12-31"
F_EPU = DATI / "p56_fred_USEPUINDXD.csv"
F_VIX = DATI / "p56_yahoo_VIX.csv"
F_VIX_P34 = DATI / "p34_yahoo_VIX.csv"
FONTE_VIX = {"fonte": "?"}


def epu() -> pd.Series:
    if not F_EPU.exists():
        r = requests.get(URL, timeout=120)
        r.raise_for_status()
        d = pd.read_csv(io.StringIO(r.text))
        d.columns = ["Date", "EPU"]
        d["Date"] = pd.to_datetime(d["Date"])
        d["EPU"] = pd.to_numeric(d["EPU"], errors="coerce")
        d = vault.taglia(d.set_index("Date").sort_index())
        vault.controlla_serie(d)
        d.to_csv(F_EPU)
    return pd.read_csv(F_EPU, index_col=0, parse_dates=True)["EPU"]


def vix() -> pd.Series:
    if not F_VIX.exists():
        try:
            import yfinance as yf
            d = yf.download("^VIX", start="2012-12-01", end="2025-01-01", progress=False, auto_adjust=False)
            if d is None or len(d) < 2000:
                raise RuntimeError("scarico Yahoo vuoto")
            d.columns = [c[0] if isinstance(c, tuple) else c for c in d.columns]
            d = d[["Adj Close", "Close"]] if "Adj Close" in d else d[["Close"]]
            FONTE_VIX["fonte"] = "yahoo"
        except Exception as e:                                   # nessuna rete o libreria: file della prova 34
            FONTE_VIX["fonte"] = f"file prova 34 ({e!r})"[:120]
            d = pd.read_csv(F_VIX_P34, index_col=0, parse_dates=True)
        d = vault.taglia(d.loc["2012-12-01":])
        vault.controlla_serie(d)
        d.to_csv(F_VIX)
    return pd.read_csv(F_VIX, index_col=0, parse_dates=True)["Close"]


if __name__ == "__main__":
    e = epu()
    print("EPU", len(e), e.index[0].date(), e.index[-1].date(), "vuoti", int(e.isna().sum()), "giorni dist.", e.index.to_series().diff().dropna().dt.days.value_counts().to_dict())
    v = vix()
    print("VIX", len(v), v.index[0].date(), v.index[-1].date(), "vuoti", int(v.isna().sum()), FONTE_VIX)
