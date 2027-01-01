"""Prova 023: dalle posizioni ai segnali di ogni martedì (solo posizioni, nessun prezzo)."""
from pathlib import Path
import numpy as np
import pandas as pd

DATI = Path(__file__).parents[1] / "dati" / "p023"
CODICI = {"099741": "EUR", "096742": "GBP", "097741": "JPY", "092741": "CHF", "090741": "CAD", "232741": "AUD", "112741": "NZD", "095741": "MXN"}
SETTE = ["EUR", "GBP", "JPY", "CHF", "CAD", "AUD", "NZD"]
PAUSE = [("2018-12-25", "2019-03-08"), ("2023-01-31", "2023-03-21")]
VERSIONI = ["A", "B", "C"]


def nette() -> pd.DataFrame:
    d = pd.read_json(DATI / "posizioni.json", dtype={"cftc_contract_market_code": str})
    d["data"] = pd.to_datetime(d["report_date_as_yyyy_mm_dd"])
    assert d["data"].max() <= pd.Timestamp("2024-12-31")
    d["n"] = (d["noncomm_positions_long_all"] - d["noncomm_positions_short_all"]) / d["open_interest_all"]
    t = d.pivot(index="data", columns="cftc_contract_market_code", values="n").rename(columns=CODICI)
    assert not t.isna().any().any()
    t["USD"] = -t[SETTE].mean(axis=1)
    return t


def posto(n: pd.DataFrame) -> pd.DataFrame:
    return n.rolling(156).apply(lambda x: (x[:-1] < x[-1]).sum() / 155, raw=True)


def segnali_rapporti(n: pd.DataFrame) -> dict:
    p = posto(n); giu = n.diff() < 0; su = n.diff() > 0
    alto = (p >= 0.90 - 1e-12).astype(float).rolling(6, min_periods=1).max() > 0
    basso = (p <= 0.10 + 1e-12).astype(float).rolling(6, min_periods=1).max() > 0
    a = (basso & (p < 0.5) & su).astype(int) - (alto & (p > 0.5) & giu).astype(int)
    b = (p <= 0.10 + 1e-12).astype(int) - (p >= 0.90 - 1e-12).astype(int)
    otto = SETTE + ["USD"]; r = n[otto].diff().rank(axis=1, method="first")
    c = (r >= 6).astype(int) - (r <= 3).astype(int); c["MXN"] = 0
    return {"A": a, "B": b, "C": c[a.columns]}


def martedi() -> pd.DatetimeIndex:
    return pd.date_range("2016-01-05", "2024-12-31", freq="W-TUE")


def in_pausa(g) -> bool:
    return any(pd.Timestamp(a) <= g <= pd.Timestamp(b) for a, b in PAUSE)


def per_martedi() -> dict:
    """Per versione: una riga per martedì con il segnale di ogni valuta (tutto zero nelle pause)."""
    n = nette(); s = segnali_rapporti(n); out = {}
    for v, t in s.items():
        righe = []
        for g in martedi():
            r = t.index[t.index <= g - pd.Timedelta(days=6)][-1]
            assert (g - r).days <= 8 or in_pausa(g), (g, r)
            righe.append(t.loc[r] * (0 if in_pausa(g) else 1))
        out[v] = pd.DataFrame(righe, index=martedi()).astype(int)
    return out
