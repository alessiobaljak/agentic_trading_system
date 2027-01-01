"""Prova 022: candele dai minuti (ora di New York + 7 ore: l'ora 0 sono le 17:00)."""
from pathlib import Path
import numpy as np
import pandas as pd

QUI = Path(__file__).parent
DATI = QUI.parent / "dati" / "p022"
DURATE = (4, 1)
SEME = 22
ANNI = range(2016, 2025)
GIORNO = 86400


def tempi(indice):
    """(secondi di Greenwich, secondi di New York + 7 ore)."""
    utc = indice.as_unit("s").asi8
    ny = indice.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    return utc, ny.as_unit("s").asi8 + 7 * 3600


def scambiabile(slot, dur):
    """Caselle in cui si scambia: 4 ore 21,1,5,9,13; 1 ora dalle 21 alle 15; giorno di scambio lun-ven."""
    n = 24 // dur
    k, g = slot % n, slot // n
    ore = (k >= 1) if dur == 4 else ((k >= 4) & (k <= 22))
    return ore & ((g + 3) % 7 < 5)


def candele(tt, o, h, l, c, dur):
    s = tt // (dur * 3600)
    i = np.flatnonzero(np.r_[True, s[1:] != s[:-1]])
    f = np.r_[i[1:], len(s)] - 1
    return {"slot": s[i], "o": o[i], "h": np.maximum.reduceat(h, i), "l": np.minimum.reduceat(l, i), "c": c[f],
            "n": (f - i + 1).astype(np.int32), "entra": (tt[i] % (dur * 3600)) < 300}


def giorni(tt, h, l):
    g = tt // GIORNO
    i = np.flatnonzero(np.r_[True, g[1:] != g[:-1]])
    n = np.r_[i[1:], len(g)] - i
    b = (n >= 60) & ((g[i] + 3) % 7 < 5)
    return {"g": g[i][b], "H": np.maximum.reduceat(h, i)[b], "L": np.minimum.reduceat(l, i)[b]}


def primo_giorno(anno):
    return int(np.datetime64(f"{anno}-01-01", "D").astype(np.int64))


def anno_di(g):
    return g.astype("datetime64[D]").astype("datetime64[Y]").astype(np.int64) + 1970
