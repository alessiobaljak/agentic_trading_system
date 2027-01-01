"""Prova 030: fine mese e segnale dagli indici di borsa."""
from __future__ import annotations
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca.coppie import TUTTE
from forex.ricerca.dati import calendario

DATI = Path(__file__).parents[1] / "dati" / "p030"
GRUPPO = "EURUSD GBPUSD USDJPY USDCHF AUDUSD NZDUSD USDCAD USDSEK USDNOK".split()
SENZA = {"PLN", "HUF", "CZK"}
COPPIE = [c for c in TUTTE if not ({c[:3], c[3:]} & SENZA)]


def fine_mesi() -> pd.DataFrame:
    """Per ogni mese 2015-2024: t (ultimo giorno di calendario) e t3 (terzultimo). Il 2015 fa solo da storia."""
    g = pd.bdate_range("2015-01-01", "2015-12-31")
    g = g[~(((g.month == 12) & (g.day == 25)) | ((g.month == 1) & (g.day == 1)))].append(calendario())
    return pd.DataFrame([{"mese": pd.Timestamp(a, m, 1), "t": x.iloc[-1], "t3": x.iloc[-3]}
                         for (a, m), x in pd.Series(g, index=g).groupby([g.year, g.month])])


@lru_cache(None)
def indice(valuta: str) -> pd.Series:
    return pd.read_csv(DATI / f"indice_{valuta}.csv", index_col=0, parse_dates=True)["c"]


def rendimento(valuta: str, giorno: pd.Timestamp):
    """r del mese fino all'ultima chiusura con data prima di `giorno`: (r, data, data del mese prima) oppure (nan, None, None)."""
    s = indice(valuta); primo = giorno.replace(day=1)
    num, den = s[s.index < giorno], s[s.index < primo]
    if not len(num) or not len(den): return np.nan, None, None
    a, b = num.index[-1], den.index[-1]
    if (giorno - a).days > 5 or (primo - b).days > 5: return np.nan, None, None
    return float(num.iloc[-1] / den.iloc[-1] - 1), a, b


def segnali(coppia: str) -> pd.DataFrame:
    """Per ogni mese 2016-2024: S e lato per la A e la B (giorno t), per la C (terzultimo giorno), quota della B (frazione di quella della A)."""
    f = fine_mesi()
    for nome, col in (("S", "t"), ("S3", "t3")):
        f[nome] = [rendimento(coppia[3:], g)[0] - rendimento(coppia[:3], g)[0] for g in f[col]]
    quote = []
    for i, s in enumerate(f["S"]):
        prima = f["S"].iloc[:i].dropna().iloc[-36:]
        sd = prima.std(ddof=1) if len(prima) >= 12 else np.nan
        quote.append(min(abs(s / sd), 2) / 2 if sd > 0 and np.isfinite(s) else 0.0)
    f["quota_B"] = quote
    f["lato"] = np.sign(f["S"]).fillna(0).astype(int); f["lato3"] = np.sign(f["S3"]).fillna(0).astype(int)
    return f[f["t"] >= "2016-01-01"].reset_index(drop=True)
