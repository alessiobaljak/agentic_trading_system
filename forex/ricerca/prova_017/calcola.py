"""Prova 017: operazioni di tutte le 48 coppie nelle tre versioni (e con la differenza doppia), al massimo 2 processi."""
from multiprocessing import Pool
import pandas as pd
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_017 import motore


def uno(x):
    return motore.coppia_intera(*x)


if __name__ == "__main__":
    registro = motore.USCITA.parents[1] / "prova_017" / "varianti.csv"
    with open(registro, "a") as f:
        for v in "ABC": f.write(f"{pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%M},{v},tutte,48,calcolo avviato,,,,,,\n")
    with Pool(2) as p:
        fatte = p.map(uno, [(c, per) for per in (1.0, 2.0) for c in TUTTE], chunksize=1)
    print("coppie calcolate", len(fatte), "operazioni (anche doppie)", sum(x["operazioni"] for x in fatte))
