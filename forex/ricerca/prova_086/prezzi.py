"""Prezzi della prova 86 dai minuti 2013-2024 (dati.minuti taglia al 31/12/2024): chiusura del giorno di scambio, prezzo delle 8:05 di Londra,
ultimo prezzo prima delle 8:05. Per le sette coppie col dollaro anche i minuti 2016-2024 (solo per la perdita dentro il giorno)."""
import numpy as np
import pandas as pd
from forex.ricerca import dati
from forex.ricerca.coppie import TUTTE, PRINCIPALI

D = "/home/user/agentic_trading_system/forex/ricerca/dati/p086/"


def griglia():
    g = pd.bdate_range("2013-01-01", "2024-12-31")
    return g[~(((g.month == 12) & (g.day == 25)) | ((g.month == 1) & (g.day == 1)))]


def main():
    G = griglia()
    alle = (G + pd.Timedelta(hours=8, minutes=5)).tz_localize("Europe/London").tz_convert("UTC").tz_localize(None).as_unit("ns")
    chiusa, mattina, prima, ritardo, min7 = {}, {}, {}, {}, {}
    for c in TUTTE:
        d = dati.minuti(c, range(2013, 2025))
        i = d.index.as_unit("ns")
        g = (i.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize()
        x = d["c"].groupby(g).last(); n = d["c"].groupby(g).size()
        chiusa[c] = x[(x.index.dayofweek < 5) & (n >= 60)].reindex(G)
        k = i.searchsorted(alle)                                            # primo minuto dalle 8:05
        kk = np.minimum(k, len(i) - 1); rit = (i[kk] - alle).total_seconds().to_numpy() / 60
        ok = (k < len(i)) & (rit >= 0) & (rit <= 5)
        mattina[c] = pd.Series(np.where(ok, d["o"].to_numpy()[kk], np.nan), G)
        ritardo[c] = pd.Series(np.where(ok, rit, np.nan), G)
        prima[c] = pd.Series(np.where(k > 0, d["c"].to_numpy()[np.maximum(k - 1, 0)], np.nan), G)
        if c in PRINCIPALI: min7[c] = d.loc["2015-12-31":, "c"]
        print(c, end=" ", flush=True)
    for nome, t in (("chiusa", chiusa), ("mattina", mattina), ("prima", prima), ("ritardo", ritardo)):
        pd.DataFrame(t).rename_axis("giorno").to_parquet(D + f"{nome}.parquet")
    pd.DataFrame(min7).sort_index().to_parquet(D + "minuti7.parquet")
    print("fatto")


if __name__ == "__main__":
    main()
