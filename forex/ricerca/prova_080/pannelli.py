"""Prova 080: pannelli a 5 minuti di tutte le coppie, letti solo con anni_di_ricerca (2013-2020). Uso: PYTHONPATH=. python3 -m forex.ricerca.prova_080.pannelli
Per ogni istante t della griglia: S = ultimo prezzo noto prima di t (vecchio al massimo 30 minuti), P = primo prezzo a cui si scambia da t in poi (entro 5 minuti),
H e L = massimo e minimo dei 5 minuti che cominciano in t. Tutti prezzi di vendita."""
import sys
from multiprocessing import Pool
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.coppie import TUTTE
DOVE = ar.DATI / "p080"


def griglia(anni=ar.STORIA):
    g = pd.date_range(f"{min(anni)}-01-01", ar.DOPO, freq="5min", inclusive="left"); ny = g.tz_localize("UTC").tz_convert("America/New_York")
    d, h, m = ny.dayofweek, ny.hour, ny.minute
    return g[~((d == 5) | ((d == 4) & ((h > 17) | ((h == 17) & (m > 0)))) | ((d == 6) & (h < 17)))]


def una(c):
    g = griglia(); d = ar.minuti(c, ar.STORIA) if c in TUTTE else ar.altri_minuti(c, [a for a in ar.STORIA if a >= 2016])
    d.index = d.index.as_unit("ns"); b = d.index.floor("5min"); k = d.groupby(b).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"))
    fine = k["c"].copy(); fine.index = fine.index + pd.Timedelta(minutes=5)
    tutta = pd.date_range(g[0], g[-1], freq="5min"); s = fine.reindex(tutta).ffill(limit=5).reindex(g)
    k = k.reindex(g)
    return np.stack([s.to_numpy("f4"), k["o"].to_numpy("f4"), k["h"].to_numpy("f4"), k["l"].to_numpy("f4")])


if __name__ == "__main__":
    DOVE.mkdir(parents=True, exist_ok=True); g = griglia(); nomi = TUTTE if len(sys.argv) < 2 else sys.argv[1:]
    with Pool(2) as p: x = np.stack(p.map(una, nomi, chunksize=1), 2)
    for i, n in enumerate("SPHL"): np.save(DOVE / f"{n}{'' if nomi is TUTTE else '_altri'}.npy", x[i])
    np.save(DOVE / "griglia.npy", g.to_numpy("datetime64[ns]")); print(x.shape, np.isnan(x[1]).mean(0).round(2))
