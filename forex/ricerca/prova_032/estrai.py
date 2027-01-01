"""Estrae, per ogni coppia e giorno lun-ven 2014-2024, i prezzi alle ore delle regole (solo in dati/p032, mai nel repository)."""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from forex.ricerca.coppie import TUTTE
from forex.ricerca.dati import minuti

USCITA = Path(__file__).resolve().parents[1] / "dati" / "p032"
GIORNI = pd.bdate_range("2014-01-01", "2024-12-31")


def istanti(ore, minuti_):
    return (GIORNI + pd.Timedelta(hours=ore, minutes=minuti_)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None).as_unit("ns").asi8


def estrai(c):
    d = minuti(c, range(2014, 2025))
    t = d.index.as_unit("ns").asi8
    o, cl = d["o"].to_numpy(), d["c"].to_numpy()
    out = {}

    def ultimo(nome, da, a):                     # ultimo minuto che comincia in [da, a)
        i = np.searchsorted(t, a) - 1
        ok = (i >= 0) & (t[np.maximum(i, 0)] >= da)
        out[nome] = np.where(ok, cl[np.maximum(i, 0)], np.nan)

    def primo(nome, da, a):                      # primo minuto che comincia in [da, a)
        i = np.minimum(np.searchsorted(t, da), len(t) - 1)
        ok = (t[i] >= da) & (t[i] < a)
        out[nome] = np.where(ok, o[i], np.nan)
        out["t" + nome] = np.where(ok, t[i], -1)

    ultimo("p15", istanti(14, 30), istanti(15, 0))
    ultimo("p1", istanti(8, 10), istanti(8, 15))
    primo("e", istanti(8, 20), istanti(8, 25))
    primo("x", istanti(15, 0), np.full(len(GIORNI), t[-1] + 1))
    pd.DataFrame(out, index=GIORNI).to_parquet(USCITA / f"ore_{c}.parquet")
    return c


if __name__ == "__main__":
    USCITA.mkdir(parents=True, exist_ok=True)
    with Pool(2) as p:
        print(len(p.map(estrai, TUTTE)), "coppie estratte")
