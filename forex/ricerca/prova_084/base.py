"""Basi comuni della ricerca 84: griglia di 5 minuti (ore di mercato, ora di Greenwich) con i prezzi d'esecuzione delle 48 coppie e le offerte riassunte.

Alla riga t (inizio t): le informazioni arrivano fino al minuto che finisce in t; il prezzo d'esecuzione è l'apertura del minuto che comincia in t + 1 minuto
(se manca, la prima entro 5 minuti). Tutto passa da anni_di_ricerca e offerte."""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar, offerte, spese
from forex.ricerca.coppie import TUTTE

TMP = Path(__file__).parents[1] / "dati" / "p084"
PASSO = 5
NY = "America/New_York"


def griglia(da="2016-01-01", a=None) -> pd.DatetimeIndex:
    g = pd.date_range(da, ar.DOPO if a is None else a, freq=f"{PASSO}min", inclusive="left", unit="ns")
    ny = g.tz_localize("UTC").tz_convert(NY); d, h = ny.dayofweek, ny.hour
    return g[~((d == 5) | ((d == 4) & (h >= 17)) | ((d == 6) & (h < 17)))]


def istante(d) -> np.ndarray: return pd.DatetimeIndex(d).as_unit("ns").asi8


def prezzi(coppia: str, g: pd.DatetimeIndex, anni=None):
    """(esecuzione, ultimo noto): esecuzione = apertura del primo minuto da t+1 a t+5; ultimo noto = chiusura dell'ultimo minuto finito in t (vecchio al più 60 minuti)."""
    d = ar.minuti(coppia, anni); i = istante(d.index); t = istante(g); M = 60_000_000_000
    k = np.searchsorted(i, t + M); k1 = np.minimum(k, len(i) - 1); e = np.where((k < len(i)) & (i[k1] <= t + PASSO * M), d["o"].to_numpy()[k1], np.nan)
    k = np.searchsorted(i, t) - 1; k1 = np.maximum(k, 0); c = np.where((k >= 0) & (i[k1] >= t - 60 * M), d["c"].to_numpy()[k1], np.nan)
    return np.log(e), np.log(c)


def forti(t) -> np.ndarray:
    """Le ore fisse in cui la spesa va per 3 (README): cinque minuti da ciascuna."""
    u = pd.DatetimeIndex(t).tz_localize("UTC") if pd.DatetimeIndex(t).tz is None else pd.DatetimeIndex(t)
    f = lambda z, h, m: (lambda q: np.abs(q.hour * 60 + q.minute - (h * 60 + m)) <= 5)(z)
    ny, lo, fr = (u.tz_convert(z) for z in (NY, "Europe/London", "Europe/Berlin")); a = u.year.to_numpy()
    lug = (a > 2022) | ((a == 2022) & (u.month.to_numpy() >= 7))
    return f(ny, 8, 30) | f(ny, 10, 0) | f(ny, 14, 0) | f(lo, 12, 0) | np.where(a >= 2020, f(lo, 7, 0), f(lo, 9, 30)) | np.where(lug, f(fr, 14, 15), f(fr, 13, 45))


def spesa(coppia: str, t) -> tuple[np.ndarray, np.ndarray]:
    """(differenza con commissione all'ora t, scarto di un ordine all'ora t), per 3 nelle ore forti."""
    f = forti(t); return spese.differenza(coppia, t, f), spese.scarto(coppia) * np.where(f, 3.0, 1.0)


def riassunto(nome: str, g: pd.DatetimeIndex, anni) -> pd.DataFrame:
    """Le offerte in ogni passo: somme e medie dei 5 minuti che finiscono in t."""
    d = offerte.minuti(nome, anni); k = (d.index + pd.Timedelta(minutes=PASSO)).floor(f"{PASSO}min") if PASSO > 1 else d.index + pd.Timedelta(minutes=1)
    k = d.index.floor(f"{PASSO}min") + pd.Timedelta(minutes=PASSO); m = (d["c"] + d["ac"]) / 2; n = d["n"]
    x = pd.DataFrame({"mid": m, "n": n, "fl": d.fl, "sud": d.su - d.giu, "mosse": d.su + d.giu, "sqn": d.sq * n, "qan": d.qa * n, "qvn": d.qv * n, "dmn": d.dm * n, "dmf": d.ac / d.c - 1, "min": 1.0, "amp": np.log(d.h / d.l)})
    r = x.groupby(k).agg({"mid": "last", "n": "sum", "fl": "sum", "sud": "sum", "mosse": "sum", "sqn": "sum", "qan": "sum", "qvn": "sum", "dmn": "sum", "dmf": "last", "min": "sum", "amp": "sum"})
    return r.reindex(g)


if __name__ == "__main__":
    g = griglia(); np.save(TMP / "g.npy", istante(g)); E, C, D, S = (np.full((len(g), 48), np.nan, np.float32) for _ in range(4))
    for j, c in enumerate(TUTTE):
        E[:, j], C[:, j] = prezzi(c, g); D[:, j], S[:, j] = spesa(c, g + pd.Timedelta(minutes=1)); print(c, end=" ", flush=True)
    for n, x in zip("ECDS", (E, C, D, S)): np.save(TMP / f"{n}.npy", x)
    print(len(g))
