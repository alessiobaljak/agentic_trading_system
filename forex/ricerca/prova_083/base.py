"""Prova 83: pannello dei prezzi per ora di New York e conto giornaliero con tutte le spese. Legge i dati solo con anni_di_ricerca."""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar, spese
from forex.ricerca.coppie import TUTTE

TMP = Path(__file__).parents[1] / "dati" / "p083"
NY = "America/New_York"


def pannello(coppia: str) -> pd.DataFrame:
    """Una riga per (giorno di scambio, ora di New York 0-23): primo prezzo dell'ora, minuto del primo prezzo, massimo, minimo, ultimo prezzo, minuti presenti."""
    f = TMP / f"ore_{coppia}_{ar.FINE.year}.parquet"
    if f.exists(): return pd.read_parquet(f)
    pezzi = []
    for a in ar.STORIA:
        d = ar.minuti(coppia, [a]); t = d.index.tz_localize("UTC").tz_convert(NY).tz_localize(None)
        g = (t + pd.Timedelta(hours=7)).normalize(); h = t.hour; x = pd.DataFrame({"g": g, "h": h, "m": t.minute, "o": d.o.to_numpy(), "hi": d.h.to_numpy(), "lo": d.l.to_numpy(), "c": d.c.to_numpy()})
        x = x[x.g.dt.dayofweek < 5]; q = x.groupby(["g", "h"])
        pezzi.append(pd.DataFrame({"o": q.o.first(), "m": q.m.first(), "hi": q.hi.max(), "lo": q.lo.min(), "c": q.c.last(), "n": q.size()}))
    p = pd.concat(pezzi); p = p[~p.index.duplicated()]; p = p[p.index.get_level_values(0) <= ar.FINE]
    TMP.mkdir(parents=True, exist_ok=True); p.to_parquet(f); return p


if __name__ == "__main__":
    for c in (sys.argv[1:] or TUTTE):
        p = pannello(c); print(c, len(p), flush=True)
