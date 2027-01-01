"""Prova 026: candele da 1 e 4 ore, misura normale, esclusioni. Nessun rendimento qui."""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import numpy as np
import pandas as pd
from forex.ricerca import dati

NY = "America/New_York"
QUI = Path(__file__).parent
PASSAGGIO = QUI.parent / "dati" / "p026"
VERSIONI = {"A": dict(ore=1, k=5.0, tenuta=4), "B": dict(ore=1, k=8.0, tenuta=4), "C": dict(ore=4, k=4.0, tenuta=12)}
BANCA = {"FED": ("USD", NY), "BCE": ("EUR", "Europe/Berlin"), "BOE": ("GBP", "Europe/London"), "BOJ": ("JPY", "Asia/Tokyo"),
         "RBA": ("AUD", "Australia/Sydney"), "SNB": ("CHF", "Europe/Zurich"), "RIKSBANK": ("SEK", "Europe/Stockholm"), "NORGES": ("NOK", "Europe/Oslo")}


def decisioni() -> dict:
    """valuta -> istanti delle decisioni in ora di Greenwich senza fuso."""
    d = pd.read_csv(QUI.parent / "banche_centrali.csv")
    out: dict = {}
    for banca, g in d.groupby("banca"):
        valuta, fuso = BANCA[banca]
        t = pd.DatetimeIndex(pd.to_datetime(g["data"] + " " + g["ora_locale"])).tz_localize(fuso).tz_convert("UTC").tz_localize(None)
        out[valuta] = t.sort_values()
    return out


def ora_ny(indice: pd.DatetimeIndex) -> pd.DatetimeIndex:
    return indice.tz_localize("UTC").tz_convert(NY).tz_localize(None)


def candele_ore(d: pd.DataFrame, ore: int) -> pd.DataFrame:
    """Candele dalle 17:00 di New York; valida solo con tutte le ore presenti e almeno 15 minuti in ognuna."""
    u = d.index.floor("h")
    h = d.groupby(u).agg({"o": "first", "c": "last"})
    h["n"] = d.groupby(u).size()
    t = ora_ny(h.index) + pd.Timedelta(hours=7)                # 17:00 di New York = mezzanotte
    inizio = h.index - pd.to_timedelta(np.asarray(t.hour) % ore, unit="h")
    h["buona"] = h["n"] >= 15
    c = h.groupby(inizio).agg(o=("o", "first"), c=("c", "last"), buone=("buona", "sum"))
    c = c[c["buone"] == ore].drop(columns="buone")
    t = ora_ny(c.index) + pd.Timedelta(hours=7)
    c["giorno"] = t.normalize()
    if ore == 1:
        c["chiave"] = c.index.tz_localize("UTC").tz_convert("Europe/London").hour
    else:
        c["chiave"] = ora_ny(c.index).hour
    c["fine"] = c.index + pd.Timedelta(hours=ore)
    c["corpo"] = c["c"] / c["o"] - 1
    return c


def misura(c: pd.DataFrame, cal: pd.DatetimeIndex) -> np.ndarray:
    """Mediana del valore assoluto del corpo, stessa ora, nei 60 giorni di scambio precedenti (almeno 40)."""
    out = np.full(len(c), np.nan)
    giorno = pd.DatetimeIndex(c["giorno"])
    chiavi = c["chiave"].to_numpy()
    for chiave in np.unique(chiavi):
        m = np.flatnonzero(chiavi == chiave)
        s = pd.Series(np.abs(c["corpo"].to_numpy()[m]), index=giorno[m])
        s = s[~s.index.duplicated()].reindex(cal)
        med = s.rolling(60, min_periods=40).median().to_numpy()
        pos = cal.searchsorted(giorno[m]) - 1                   # ultimo giorno di calendario strettamente prima
        out[m] = np.where(pos >= 0, med[np.maximum(pos, 0)], np.nan)
    return out


def ora_ammessa(c: pd.DataFrame, ore: int, ultima_fine: int = 12) -> np.ndarray:
    fine = ora_ny(pd.DatetimeIndex(c["fine"]))
    ok = np.asarray((fine.hour >= 19) | (fine.hour <= ultima_fine))
    if ore == 1:
        i = c.index.tz_localize("UTC")
        ok &= ~np.asarray(i.tz_convert(NY).hour.isin([8, 10, 14]))
        ok &= ~np.asarray(i.tz_convert("Europe/London").hour.isin([7, 9, 12]))
        ok &= ~np.asarray(i.tz_convert("Europe/Berlin").hour.isin([13, 14]))
    return ok


def con_decisione(c: pd.DataFrame, coppia: str, ore: int, dec: dict) -> np.ndarray:
    """Vero se la candela, o l'intervallo di uguale durata prima, contiene una decisione di una delle due valute."""
    out = np.zeros(len(c), bool)
    inizio = c.index.to_numpy()
    passo = np.timedelta64(ore, "h")
    for v in (coppia[:3], coppia[3:]):
        if v not in dec:
            continue
        t = dec[v].to_numpy()
        out |= np.searchsorted(t, inizio + passo, side="left") > np.searchsorted(t, inizio - passo, side="left")
    return out
