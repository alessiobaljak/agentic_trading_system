"""Dalle serie preparate alle decisioni (lato -1, 0, +1) di ogni versione. Nessun prezzo di uscita, nessun rendimento."""
import numpy as np
import pandas as pd
from pathlib import Path
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI

FUORI = Path("/home/user/agentic_trading_system/forex/ricerca/dati/p075")
GRUPPO = PRINCIPALI + INCROCI
ALTRE = [c for c in TUTTE if c not in GRUPPO]
VALUTE = sorted(["USD", "EUR", "GBP", "JPY", "CHF", "AUD", "NZD", "CAD"])
VENERDI = pd.date_range("2016-01-01", "2024-12-27", freq="W-FRI")   # le 470 settimane di segnale


def carica(coppia: str) -> pd.DataFrame:
    return pd.read_parquet(FUORI / f"{coppia}.parquet")


def settimane(e: pd.DataFrame) -> pd.DataFrame:
    """Una riga per settimana (data del venerdì), dal 2015."""
    ven = e.index + pd.to_timedelta(4 - e.index.dayofweek, unit="D")
    s = e.groupby(ven)[["su", "giu", "n"]].sum()
    s["valida"] = s["n"] >= 800
    s["S"] = (s["su"] - s["giu"]) / (s["su"] + s["giu"])
    return s


def soglia_passata(x: pd.Series, finestra: int, minimo: int, q: float) -> pd.Series:
    """Quantile q degli |S| validi precedenti (il corrente escluso). x contiene solo le righe valide."""
    return x.abs().rolling(finestra, min_periods=minimo).quantile(q).shift(1)


def decisioni_A(e: pd.DataFrame) -> pd.Series:
    s = settimane(e)
    v = s.loc[s["valida"], "S"]
    soglia = soglia_passata(v, 52, 26, 0.5)
    lato = pd.Series(np.where(v.abs() > soglia, -np.sign(v), 0.0), index=v.index)
    return lato.reindex(VENERDI).fillna(0).astype(int)


def decisioni_C(e: pd.DataFrame) -> pd.Series:
    """Indice = giorno di scambio del segnale."""
    n = e["n"]
    tot = e["su"] + e["giu"]
    valido = (n >= 150) & (tot > 0)
    v = ((e["su"] - e["giu"]) / tot)[valido]
    soglia = soglia_passata(v, 250, 125, 2 / 3)
    lato = pd.Series(np.where(v.abs() > soglia, -np.sign(v), 0.0), index=v.index)
    return lato.reindex(e.index).fillna(0).astype(int)


def decisioni_B() -> pd.DataFrame:
    S = {}
    for c in GRUPPO:
        s = settimane(carica(c))
        S[c] = s["S"].where(s["valida"]).reindex(VENERDI)
    S = pd.DataFrame(S)
    punti = pd.DataFrame({v: pd.concat([S[c] if c[:3] == v else -S[c] for c in GRUPPO if v in (c[:3], c[3:])], axis=1).mean(axis=1)
                          for v in VALUTE})
    out = pd.DataFrame(0, index=VENERDI, columns=GRUPPO)
    for g, riga in punti.iterrows():
        ordine = riga.dropna().sort_values(kind="stable")
        basse, alte = list(ordine.index[:2]), list(ordine.index[-2:])
        for b in basse:
            for a in alte:
                if b + a in GRUPPO:
                    out.at[g, b + a] = 1
                else:
                    out.at[g, a + b] = -1
    return out
