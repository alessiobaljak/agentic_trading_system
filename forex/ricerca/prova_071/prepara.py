"""Prova 071: per ogni coppia, prezzo a ogni entrata (primo minuto dalle 11:00 di New York, entro 30) e chiusura di ogni giorno. Una coppia alla volta."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI)); sys.path.insert(0, str(QUI.parents[2]))
from forex.ricerca import dati
from forex.ricerca.coppie import TUTTE
from segnale import VALUTE, calendario_entrate

FUORI = QUI.parent / "dati" / "p071"
NOTE = set(VALUTE) | {"USD"}
COPPIE = [c for c in TUTTE if c[:3] in NOTE and c[3:] in NOTE]
PRINCIPALI_A = ["EURUSD", "USDJPY", "GBPUSD", "USDCHF", "USDCAD", "AUDUSD", "NZDUSD", "USDMXN"]


def primo_prezzo(m: pd.DataFrame, istanti: pd.DatetimeIndex):
    """istanti in ora di Greenwich senza fuso -> (prezzo, ora del minuto); NaN se nessun minuto entro 30."""
    idx = m.index.as_unit("ns"); i = idx.searchsorted(istanti.as_unit("ns"))
    p = np.full(len(istanti), np.nan); quando = np.full(len(istanti), np.datetime64("NaT"), "datetime64[ns]")
    for k, j in enumerate(i):
        if j < len(idx) and idx[j] - istanti[k] < pd.Timedelta(minutes=30):
            p[k] = m["o"].iat[j]; quando[k] = idx[j].to_datetime64()
    return p, quando


def utc(giorno: pd.Timestamp) -> pd.Timestamp:
    return (giorno + pd.Timedelta(hours=11)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)


def main():
    cal = dati.calendario()
    e = calendario_entrate(); e = e[(e.entrata.dt.year >= 2016) & (e.entrata.dt.year <= 2024)].reset_index(drop=True)
    giorno = pd.DatetimeIndex(e.entrata.dt.tz_localize(None)).normalize()
    giorno = pd.DatetimeIndex([cal[cal.searchsorted(g)] for g in giorno])
    # «giorno senza mercato»: nessuna delle otto coppie col dollaro ha un prezzo -> giorno di scambio dopo
    spostate = 0
    while True:
        t = pd.DatetimeIndex([utc(g) for g in giorno]); manca = np.ones(len(t), bool)
        for c in PRINCIPALI_A:
            manca &= np.isnan(primo_prezzo(dati.minuti(c), t)[0])
        if not manca.any():
            break
        spostate += int(manca.sum())
        giorno = pd.DatetimeIndex([cal[cal.searchsorted(g) + 1] if x else g for g, x in zip(giorno, manca)])
    prezzi, ore, chiusure = {}, {}, {}
    for c in COPPIE:
        m = dati.minuti(c)
        prezzi[c], ore[c] = primo_prezzo(m, t)
        chiusure[c] = dati.giorni(c)["c"].reindex(cal).ffill()
        del m
    pd.DataFrame(prezzi).to_parquet(FUORI / "entrate.parquet")
    pd.DataFrame(ore).to_parquet(FUORI / "ore.parquet")
    pd.DataFrame(chiusure, index=cal).to_parquet(FUORI / "chiusure.parquet")
    pd.DataFrame({"rapporto": e.rapporto, "giorno": giorno, "istante": t, "senza": e.senza}).to_parquet(FUORI / "calendario.parquet")
    p = pd.DataFrame(prezzi)
    print("coppie con dati:", len(COPPIE), "entrate:", len(t), "spostate per giorno senza mercato:", spostate, "entrate doppie:", int(t.duplicated().sum()))
    print("prezzi mancanti sulle otto:", int(p[PRINCIPALI_A].isna().sum().sum()), "su tutte:", int(p.isna().sum().sum()), "chiusure mancanti:", int(pd.DataFrame(chiusure).isna().sum().sum()))


if __name__ == "__main__":
    main()
