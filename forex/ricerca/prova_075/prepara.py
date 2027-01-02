"""Una coppia alla volta: dai minuti 2015-2024 estrae le poche serie che servono e le salva in dati/p075/ (niente rendimenti di strategia)."""
import numpy as np
import pandas as pd
from pathlib import Path
from forex.ricerca import dati
from forex.ricerca.coppie import TUTTE

FUORI = Path("/home/user/agentic_trading_system/forex/ricerca/dati/p075")
NY = "America/New_York"


def settimanali():
    g = pd.bdate_range("2015-01-01", "2024-12-31")
    return g


def squilibrio(d: pd.DataFrame) -> pd.DataFrame:
    """Per ogni giorno di scambio: somma r² in salita, in discesa, numero di rendimenti."""
    c = d["c"]
    blocco = c.index.floor("5min")
    b = c.groupby(blocco).last()
    ny = b.index.tz_localize("UTC").tz_convert(NY)
    tieni = ~((ny.hour == 16) | (ny.hour == 17))
    b, ny = b[tieni], ny[tieni]
    r = np.log(b.to_numpy())
    r = np.diff(r)
    attaccati = (b.index[1:] - b.index[:-1]) == pd.Timedelta(minutes=5)
    giorno = (ny.tz_localize(None) + pd.Timedelta(hours=7)).normalize()[1:]
    r, giorno = r[attaccati], giorno[attaccati]
    x = pd.DataFrame({"su": np.where(r > 0, r * r, 0.0), "giu": np.where(r < 0, r * r, 0.0), "n": 1}, index=giorno)
    x = x.groupby(level=0).sum()
    return x[x.index.dayofweek < 5]


def istanti_805(giorni: pd.DatetimeIndex) -> pd.DatetimeIndex:
    return (giorni + pd.Timedelta(hours=8, minutes=5)).tz_localize("Europe/London").tz_convert("UTC").tz_localize(None)


def istanti_17(giorni: pd.DatetimeIndex) -> pd.DatetimeIndex:
    return (giorni + pd.Timedelta(hours=17)).tz_localize(NY).tz_convert("UTC").tz_localize(None)


def una(coppia: str) -> None:
    d = dati.minuti(coppia, range(2015, 2025))
    idx = d.index.as_unit("ns").asi8
    giorni = settimanali()
    sq = squilibrio(d)
    # 8:05 di Londra: primo minuto fra 8:05 e 8:10
    t = istanti_805(giorni).as_unit("ns").asi8
    i = np.searchsorted(idx, t, "left")
    i2 = np.minimum(i, len(idx) - 1)
    ok = (i < len(idx)) & (idx[i2] - t <= 5 * 60 * 10**9) & (idx[i2] >= t)
    o, c = d["o"].to_numpy(), d["c"].to_numpy()
    prima = np.maximum(i - 1, 0)
    e = pd.DataFrame({"ora": np.where(ok, idx[i2], t), "p": np.where(ok, o[i2], np.nan),
                      "ultimo": np.where(ok, o[i2], c[prima])}, index=giorni)
    # 17:00 di New York: ultimo minuto che comincia prima
    t17 = istanti_17(giorni).as_unit("ns").asi8
    j = np.searchsorted(idx, t17, "left") - 1
    e["c17"] = np.where(j >= 0, c[np.maximum(j, 0)], np.nan)
    e["ora17"] = idx[np.maximum(j, 0)]
    e = e.join(sq).fillna({"su": 0.0, "giu": 0.0, "n": 0})
    e.to_parquet(FUORI / f"{coppia}.parquet")


if __name__ == "__main__":
    FUORI.mkdir(parents=True, exist_ok=True)
    for c in TUTTE:
        una(c)
    print("coppie preparate", len(TUTTE))
