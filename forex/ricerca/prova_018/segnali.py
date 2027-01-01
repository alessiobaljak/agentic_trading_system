"""Prova 018: forza delle valute e segnali delle tre durate. Nessun rendimento qui dentro."""
from __future__ import annotations
import numpy as np
import pandas as pd
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_018.motore import LAVORO, DURATE, GIORNI_SEGNALE

OTTO = "USD EUR GBP JPY CHF AUD NZD CAD".split()
VENTOTTO = [c for c in TUTTE if c[:3] in OTTO and c[3:] in OTTO]
ALTRE = [c for c in TUTTE if c not in VENTOTTO]
SOGLIA = 3.0
NOMI = {1: "A", 2: "B", 4: "C"}


def mosse(n: int) -> pd.DataFrame:
    return pd.DataFrame({c: pd.read_parquet(LAVORO / f"candele_{c}.parquet")[f"z{n}"] for c in TUTTE}).reindex(GIORNI_SEGNALE)


def forze(z: pd.DataFrame) -> pd.DataFrame:
    f = {}
    for v in OTTO:
        m = pd.concat([z[c] if c[:3] == v else -z[c] for c in VENTOTTO if v in (c[:3], c[3:])], axis=1)
        f[v] = m.mean(axis=1).where(m.count(axis=1) >= 5)
    for v in sorted({x for c in ALTRE for x in (c[:3], c[3:])} - set(OTTO)):
        pezzi = []
        for c in ALTRE:
            if c[:3] == v and c[3:] in OTTO: pezzi.append(f[c[3:]] + z[c])
            elif c[3:] == v and c[:3] in OTTO: pezzi.append(f[c[:3]] - z[c])
        f[v] = pd.concat(pezzi, axis=1).mean(axis=1)
    return pd.DataFrame(f)


def segnali(n: int):
    """(gruppo delle 28: giorno, coppia, lato) e (tabella giorno x coppia del lato per le coppie singole)."""
    f = forze(mosse(n)); g = []
    for giorno, r in f[OTTO].iterrows():
        r = r.dropna()
        if len(r) < 7 or r.max() - r.min() < SOGLIA: continue
        su, giu = r.idxmax(), r.idxmin()
        g.append((giorno, su + giu, 1) if su + giu in VENTOTTO else (giorno, giu + su, -1))
    gruppo = pd.DataFrame(g, columns=["giorno", "coppia", "lato"])
    lati = {}
    for c in TUTTE:
        p = f[c[:3]] - f[c[3:]]
        lati[c] = np.sign(p).where(p.abs() >= SOGLIA, 0).fillna(0).astype(int)
    return gruppo, pd.DataFrame(lati)
