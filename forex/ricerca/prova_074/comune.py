"""Prova 074: pezzi comuni. Regole in REGOLE.md, letture in AMBIGUITA.md."""
from __future__ import annotations
import sys
from pathlib import Path

QUI = Path(__file__).parent
sys.path.insert(0, str(QUI.parents[2]))

import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE

DAT = QUI.parent / "dati" / "p074"
DAT.mkdir(parents=True, exist_ok=True)
GRUPPO = ["AUDJPY", "NZDJPY", "ZARJPY", "USDJPY", "GBPJPY", "CADJPY"]
VERSIONI = {"A": (2.0, 10), "B": (2.0, 15), "C": (1.5, 10)}      # soglia in sigma, ora di uscita a Tokyo
QUOTA = 0.5
MINUTO = np.timedelta64(1, "m")


def carica(coppia: str):
    """Minuti ripuliti e l'indice in minuti interi dall'epoca (UTC)."""
    d = dati.minuti(coppia)
    return d, d.index.values.astype("datetime64[m]").astype(np.int64)


def in_minuti(t) -> np.ndarray:
    return np.asarray(pd.DatetimeIndex(t).values).astype("datetime64[m]").astype(np.int64)


def da_minuti(m) -> pd.DatetimeIndex:
    return pd.DatetimeIndex(np.asarray(m, dtype=np.int64).astype("datetime64[m]").astype("datetime64[ns]"))


def chiusure(coppia: str, d: pd.DataFrame) -> pd.Series:
    """Chiusura di mezzo di ogni giorno di scambio valido; indice = data del giorno."""
    ny = d.index.tz_localize("UTC").tz_convert("America/New_York")
    giorno = (ny.tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    n = pd.Series(1, index=giorno).groupby(level=0).size()
    validi = n[(n >= 60) & (n.index.dayofweek < 5)].index
    fuori = (ny.hour == 16) & (ny.minute >= 55)
    x = pd.DataFrame({"g": giorno, "c": d["c"].to_numpy(), "t": d.index})[~fuori]
    u = x.groupby("g").tail(1).set_index("g")
    u = u[u.index.isin(validi)]
    return pd.Series(u["c"].to_numpy() * (1 + spese.differenza(coppia, u["t"]) / 2), index=u.index)


def mattine(coppia: str) -> pd.DataFrame:
    """Una riga per ogni mattina di Tokyo lun-ven: riferimento, sigma, prezzo di adesso, disponibilità dell'entrata."""
    d, t = carica(coppia)
    cl = chiusure(coppia, d)
    g, c = cl.index.values.astype("datetime64[D]"), cl.to_numpy()
    r = np.full(len(c), np.nan)
    r[1:] = c[1:] / c[:-1] - 1
    sig = pd.Series(r).rolling(20, min_periods=20).std(ddof=1).to_numpy()
    T = pd.bdate_range("2016-01-01", "2024-12-31")
    u0 = in_minuti(T - pd.Timedelta(hours=1))                          # 8:00 di Tokyo = 23:00 UTC del giorno prima
    rif = np.searchsorted(g, T.values.astype("datetime64[D]"), "left") - 2      # penultimo giorno di scambio finito
    i = np.searchsorted(t, u0, "left") - 1
    j = np.searchsorted(t, u0, "left")
    ora = (i >= 0) & (t[np.maximum(i, 0)] >= u0 - 6)
    entra = (j < len(t)) & (t[np.minimum(j, len(t) - 1)] <= u0 + 5)
    m = pd.DataFrame({"T": T, "u0": u0})
    ok_r = rif >= 0
    k = np.maximum(rif, 0)
    m["rif_giorno"] = pd.DatetimeIndex(np.where(ok_r, g[k], np.datetime64("NaT")))
    m["rif"] = np.where(ok_r, c[k], np.nan)
    m["sigma"] = np.where(ok_r, sig[k], np.nan)
    m["c_ora"] = np.where(ora, d["c"].to_numpy()[np.maximum(i, 0)], np.nan)
    m["t_ora"] = np.where(ora, t[np.maximum(i, 0)], -1)
    m["d_ora"] = np.nan
    m.loc[ora, "d_ora"] = spese.differenza(coppia, da_minuti(t[i[ora]]))
    m["adesso"] = m["c_ora"] * (1 + m["d_ora"] / 2)
    m["mosso"] = m["adesso"] / m["rif"] - 1
    m["presenti_ora_prima"] = np.searchsorted(t, u0, "left") - np.searchsorted(t, u0 - 60, "left")
    m["entra"] = entra
    m["t_entrata"] = np.where(entra, t[np.minimum(j, len(t) - 1)], -1)
    return m


def segnale(m: pd.DataFrame, soglia: float) -> pd.Series:
    return (m["mosso"] <= -soglia * m["sigma"]).fillna(False)
