"""Prova 081, ricerca nei dati: la tabella dei prezzi giornalieri ricavata dai minuti e il conto con tutte le spese.

  tavola()           prezzi di tutte le coppie a ogni ora di New York più 10 minuti e alle 17:00, per ogni giorno di scambio (giorno = quello in cui finisce)
  conto(...)         il guadagno netto del conto, giorno per giorno, di una tabella di quote decise a un'ora fissa

L'ora di ogni scambio è «ora e dieci» di New York: fuori dalle finestre con la spesa per tre di forex/README.md (le 8:10 cadono in quella della Banca centrale europea
da luglio 2022: non si usano). Il prezzo dello scambio è l'apertura del primo minuto da HH:10 in poi, entro 5 minuti; il segnale vede solo i prezzi prima di HH:10.
I dati arrivano solo da `anni_di_ricerca`."""
from __future__ import annotations
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar, spese
from forex.ricerca.coppie import TUTTE

QUI = Path(__file__).parent
TMP = ar.DATI / "p081" / f"tavola_{ar.FINE.year}"
NY = "America/New_York"
ORE = range(24)
VALUTE = sorted({c[:3] for c in TUTTE} | {c[3:] for c in TUTTE})


def _istanti(giorni: pd.DatetimeIndex, ora: int, minuto: int = 10) -> np.ndarray:
    """Istante di Greenwich (microsecondi) di HH:MM di New York nel giorno di scambio: dalle 17 in poi è la sera del giorno di calendario prima."""
    g = giorni - pd.Timedelta(days=1) if ora >= 17 else giorni
    t = (g + pd.Timedelta(hours=ora, minutes=minuto)).tz_localize(NY, ambiguous=True, nonexistent="shift_forward").tz_convert("UTC").tz_localize(None)
    return t.values.astype("datetime64[us]").astype("int64")


def _una(coppia: str) -> str:
    f = TMP / f"{coppia}.parquet"
    if f.exists(): return coppia
    d = ar.minuti(coppia, ar.STORIA); i = d.index.values.astype("datetime64[us]").astype("int64")
    o, c, h, l = (d[k].to_numpy(float) for k in "ochl")
    gg = pd.bdate_range("2013-01-01", ar.FINE); out = pd.DataFrame(index=gg); MIN = 60_000_000
    for ora in ORE:
        t = _istanti(gg, ora); k = np.searchsorted(i, t); ok = k < len(i); kk = np.minimum(k, len(i) - 1)
        ok &= (i[kk] - t) <= 5 * MIN; out[f"e{ora}"] = np.where(ok, o[kk], np.nan)                  # prezzo a cui si scambia
        p = k - 1; okp = p >= 0; p = np.maximum(p, 0); okp &= (t - i[p]) <= 24 * 60 * MIN
        out[f"s{ora}"] = np.where(okp, c[p], np.nan); out[f"v{ora}"] = np.where(okp, (t - i[p]) / MIN, np.nan)   # ultimo prezzo noto e la sua età in minuti
    t = _istanti(gg, 16, 59) + MIN; k = np.searchsorted(i, t) - 1; okp = k >= 0; k = np.maximum(k, 0); eta = (t - i[k]) / MIN
    out["chiusura"] = np.where(okp & (eta < 24 * 60), c[k], np.nan); out["eta"] = eta
    g = (pd.DatetimeIndex(d.index).tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    q = d.groupby(g); out["max"], out["min"], out["minuti"] = q["h"].max().reindex(gg), q["l"].min().reindex(gg), q.size().reindex(gg).fillna(0)
    TMP.mkdir(parents=True, exist_ok=True); out.to_parquet(f); return coppia


def prepara(processi: int = 2) -> None:
    with ProcessPoolExecutor(processi) as p:
        for c in p.map(_una, TUTTE): print(c, end=" ", flush=True)


def ora_di_new_york(giorni, ora) -> np.ndarray:
    """L'ora di New York dello scambio: un numero, oppure «L» = le 16:10 di Londra, che sono le 11:10 di New York tranne nelle settimane in cui l'ora legale non coincide (12:10)."""
    g = pd.DatetimeIndex(giorni)
    return np.asarray((g + pd.Timedelta(hours=16)).tz_localize("Europe/London").tz_convert(NY).hour) if ora == "L" else np.full(len(g), int(ora))


def istanti_new_york(giorni, ora) -> pd.DatetimeIndex:
    return (pd.DatetimeIndex(giorni) + pd.to_timedelta(ora_di_new_york(giorni, ora), unit="h") + pd.Timedelta(minutes=10)).tz_localize(NY)


def tavola(nome: str, coppie=TUTTE) -> pd.DataFrame:
    """nome = e11, s11, v11 (oppure eL, sL, vL: alle 16:10 di Londra), chiusura, eta, max, min, minuti."""
    if nome[1:] == "L":
        h = {k: tavola(f"{nome[0]}{k}", coppie) for k in (11, 12, 10)}; o = ora_di_new_york(h[11].index, "L"); out = h[11].copy()
        for k in (10, 12): out[o == k] = h[k][o == k]
        if not np.isin(o, (10, 11, 12)).all(): raise ValueError("ora di Londra fuori dal previsto")
        return out
    for c in coppie: _una(c)
    return pd.DataFrame({c: pd.read_parquet(TMP / f"{c}.parquet", columns=[nome])[nome] for c in coppie})


if __name__ == "__main__":
    prepara(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
